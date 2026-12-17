"""Trace the DB3 B+ sampling faces and the bolt end constraints in both spatial inputs."""
import argparse
import io
import json
import re
import zipfile
from collections import defaultdict

import numpy as np

from local_checks import ROOT, LAYOUTS, STATES, DETAIL, project, read, require, write


FACES = np.array([(0,1,2,3), (4,7,6,5), (0,4,5,1), (1,5,6,2), (2,6,7,3), (3,7,4,0)])
OPPOSITE = (1,0,4,5,2,3)
EDGES = [(i,i//4*4+(i+1)%4) for i in range(8)] + [(i,i+4) for i in range(4)]
RULES = {'IIW': (0.4, 1., 5./3., -2./3.), 'DNV': (0.5, 1.5, 1.5, -0.5)}
SAMPLES = ROOT / 'Inputs'


def block(deck, part, kind):
    start = deck.index(b'*Part, name='+part+b'\n*Node\n')
    start = deck.index(b'*Node\n',start)+6
    middle = deck.index(b'*Element, type='+kind+b'\n', start)
    tail = deck.index(b'\n',middle)+1
    end = deck.index(b'*',tail)
    nodes = np.loadtxt(io.BytesIO(deck[start:middle]), delimiter=',')
    cells = np.loadtxt(io.BytesIO(deck[tail:end]), delimiter=',', dtype=int)
    for x in (nodes, cells):
        require(np.all(x[:, 0] == np.arange(1,len(x)+1)), 'Unexpected label sequence.')
    return np.vstack([np.zeros(3), nodes[:,1:]]), cells[:,1:]


def bolt_mesh(deck):
    assembly = deck[deck.index(b'*Assembly'):].decode('ascii')
    sets = {}
    for match in re.finditer(r'\*Nset, nset=(\w+), internal, instance=([^\n,]+)\n([^*]+)', assembly):
        name, instance, listed = match.groups()
        sets[name] = instance, tuple(map(int,re.findall(r'\d+',listed)))
    ends = {}
    for solid, beam in re.findall(r'\*MPC\nBEAM, (\w+), (\w+)', assembly):
        instance, (label,) = sets[beam]
        require((instance,label) not in ends, 'Duplicate beam end.')
        ends[instance,label] = sets[solid]
    require(len(ends) == 192, 'Expected 192 BEAM constraints.')
    result = []
    for part, group, n in [(b'LS1','side',72), (b'LS2','main',24)]:
        xyz, conn = block(deck, part, b'B31')
        inst = part.decode()+'-1'
        for b, line in enumerate(conn.reshape(n,10,2)):
            require(np.all(line[:-1,1] == line[1:,0]), 'Non-consecutive beam elements.')
            distances = np.linalg.norm(xyz[line[:,1]]-xyz[line[:,0]],axis=1)
            span = np.linalg.norm(xyz[line[0,0]]-xyz[line[-1,1]])
            require(abs(distances.sum()-span) < 1.e-5 and np.ptp(distances) < 0.001,
                    'Unexpected beam geometry.')
            for j in (0,9):
                node = int(line[j, int(j==9)])
                surface, labels = ends[inst,node]
                result.append(dict(bolt=f'{group}_{b+1:02d}', instance=inst,
                                   beam_length_mm=span, ordinal=j+1, element=b*10+j+1,
                                   element_length_mm=distances[j], end_node=node, constraint='BEAM',
                                   solid_instance=surface, solid_nodes=len(labels),
                                   solid_labels=' '.join(map(str,labels))))
    return result


def spatial_mesh(root, tables):

    with zipfile.ZipFile(root/'Numerical_Tables/Finite_element_inputs.zip') as archive:
        entries = archive.namelist()[3:]
        require(len(entries)==2 and all('spatial' in name for name in entries), 'Spatial input pair.')
        for k,name in enumerate(entries):
            deck = archive.read(name).replace(b'\r\n', b'\n')
            nodes, bricks = block(deck, b'XG0913', b'C3D8R')
            key = b'*Instance, name=XG0913-1-rad-2, part=XG0913\n'
            start = deck.index(key)+len(key)
            data = deck[start:deck.index(b'*End Instance',start)].splitlines()
            require([list(map(float,r.split(b','))) for r in data] ==
                    [[0.,0.,0.],[0.,0.,0.,0.,0.,1.,90.]], 'Unexpected brace transform.')
            xyz = nodes[:,[1,0,2]]*[-1.,1.,1.]
            mpc = bolt_mesh(deck)
            if k==0:
                ref = xyz, bricks, mpc
            else:
                require(np.array_equal(xyz,ref[0]) and np.array_equal(bricks,ref[1])
                        and mpc==ref[2], 'Inconsistent spatial model geometry.')
            del deck
    tables['bolt_ends'] = mpc

    return xyz.astype(np.float32).astype(float), bricks


def unit(v):
    return v/np.linalg.norm(v)


def wall(x):
    tangent = unit(x[365]-x[364])
    u = unit(x[395]-x[364])
    v = unit(np.cross(tangent,u))
    grid = x-x[364]
    length = grid@tangent
    yz = grid@np.stack([u,v],axis=1)
    ref = yz[[364,395,356,388]]
    fit = np.linalg.lstsq(np.column_stack((2*ref,np.ones(4))), (ref**2).sum(axis=1), rcond=None)[0]
    radius = np.sqrt(fit[2]+fit[:2]@fit[:2])
    yz -= fit[:2]
    r = np.linalg.norm(yz,axis=1)
    require(abs(radius-162.5)<0.01, 'Unexpected outer radius.')
    theta = np.arctan2(yz[:,1],yz[:,0])
    sign = np.sign(yz[388,0]*(-np.sin(theta[388])))
    phi = theta-theta[388]
    rel = sign*np.arctan2(np.sin(phi),np.cos(phi))
    outer = np.abs(r-radius)<0.005
    a = np.sort(rel[outer])
    groups = np.split(a, np.flatnonzero(np.diff(a)>1.e-5)+1)
    columns = np.array([z.mean() for z in groups])
    columns = columns[(columns>=-1.e-5)&(columns<0.20)]
    columns[np.abs(columns)<1.e-5] = 0.
    require(columns[0]==0., 'Missing toe column.')
    arc = np.r_[0., np.cumsum(2*radius*np.sin(0.5*np.diff(columns)))]
    distance = np.full(len(x),np.nan)
    for angle,s in zip(columns,arc):
        distance[outer & (np.abs(rel-angle)<1.e-5)] = s

    def normal(pt):
        radial = unit((pt-x[364])@np.stack([u,v],axis=1) - fit[:2])
        return sign*(-radial[1]*u + radial[0]*v)

    return np.column_stack([length,distance]), r, radius, normal, tangent


def q1(uv):
    u,v = uv
    a = np.array([-1.,1.,1.,-1.])
    b = np.array([-1.,-1.,1.,1.])
    weight = (1.+a*u)*(1.+b*v)/4.
    gradient = np.stack([a*(1.+b*v), b*(1.+a*u)],axis=1)/4.
    return weight,gradient


def inverse(vertices, target):
    uv = np.zeros(2)
    for _ in range(15):
        w,g = q1(uv)
        misfit = w@vertices-target
        if np.linalg.norm(misfit)<1.e-11:
            break
        uv -= np.linalg.solve(vertices.T@g,misfit)
    w,g = q1(uv)
    if np.linalg.norm(w@vertices-target)<1.e-7 and max(abs(uv))<=1.+1.e-6:
        return uv,w,np.linalg.cond(vertices.T@g)


def stack_through_wall(e, side, cells, incident, radial, radius):
    count = 1
    while count<20:
        inside = cells[e,FACES[OPPOSITE[side]]]
        others = set.intersection(*(incident[n] for n in inside))-{e}
        if not others:
            require(np.max(np.abs(radial[inside]-(radius-9.)))<0.005,'Unexpected interior wall.')
            return count
        e, = others
        side, = [j for j,nodes in enumerate(cells[e,FACES]) if set(nodes)==set(inside)]
        count += 1
    raise ValueError('Unresolved through-wall stack.')


def check_sites(root, x, cells, tables):
    param, radial, radius, normal, tangent = wall(x)
    active = np.isfinite(param[:,1]) & (param[:,0]>-30.) & (param[:,0]<90.)
    nearby = np.flatnonzero(active[cells].any(axis=1))
    incident = defaultdict(set)
    for e in range(len(cells)):
        for n in cells[e]:
            incident[n].add(e)
    candidates = []
    for e in nearby:
        for side, quad in enumerate(cells[e,FACES]):
            if not active[quad].all():
                continue
            if len(set.intersection(*(incident[n] for n in quad)))==1:
                candidates.append((e,side,quad,param[quad]))
    stations = {int(r['station']):r for r in read(root/'Weld_Response/Data/Stations.csv')
                if r['hotspot']==DETAIL and r['method']=='IIW'}
    samples = {}
    for row in read(SAMPLES/'db3_locations.csv'):
        s, f, toe = int(row['station']),float(row['fraction_t']),int(row['toe_node'])
        xyz = [float(stations[s][k+'_mm']) for k in 'xyz']
        require(np.linalg.norm(x[toe]-xyz)<1.e-6 and abs(param[toe,1])<1.e-7,'Toe registration.')
        target = np.array([param[toe,0],9.*f])
        hits, crossing = [], []
        for e,side,quad,p in candidates:
            for a,b in zip(p,np.roll(p,-1,axis=0)):
                if (a[1]-target[1])*(b[1]-target[1])<=0 and a[1]!=b[1]:
                    crossing.append(a[0]+(b[0]-a[0])*(target[1]-a[1])/(b[1]-a[1]))
            if (p.min(axis=0)>target+1.e-5).any() or (p.max(axis=0)<target-1.e-5).any():
                continue
            hit = inverse(p,target)
            if hit:
                hits.append((e,side,quad,p,*hit))
        require(crossing and len(hits)==int(row['eligible']), 'Offset eligibility mismatch.')
        values = dict(station=s, toe_node=toe, fraction_t=f, offset_mm=9*f,
                      axial_coordinate_mm=target[0], first_axial_crossing_mm=min(crossing),
                      axial_margin_mm=target[0]-min(crossing), containing_faces=len(hits))
        if hits:
            e,side,quad,p,uv,w,cond = hits[0]
            pt = w@x[quad]
            def fields(name,n=3):
                return np.array([float(row[f'{name}_{j+1}']) for j in range(n)])
            require(e+1==int(row['element']) and row['face']==f'S{side+1}'
                    and np.array_equal(quad,fields('node',4)), 'Sampling face mismatch.')
            require(max(abs(w-fields('weight',4)))<1.e-7 and np.linalg.norm(pt-fields('xyz'))<1.e-6,
                    'Interpolation mismatch.')
            frame = np.column_stack([normal(pt),tangent])
            require(np.linalg.norm(frame-np.column_stack([fields('n'),fields('t')]))<1.e-8,
                    'Inconsistent surface basis.')
            samples[s,f] = frame,quad,w
            lines = np.linalg.norm(x[quad]-x[np.roll(quad,-1)],axis=1)
            lengths = np.array([np.linalg.norm(x[cells[e,i]]-x[cells[e,j]]) for i,j in EDGES])
            layers = stack_through_wall(e,side,cells,incident,radial,radius)
            values.update(element=e+1, face=f'S{side+1}', layers=layers,
                          face_min_edge_mm=lines.min(), face_max_edge_mm=lines.max(),
                          face_min_edge_over_t=lines.min()/9.,face_max_edge_over_t=lines.max()/9.,
                          brick_min_edge_mm=lengths.min(),brick_max_edge_mm=lengths.max(),
                          u=uv[0],v=uv[1],jacobian_cond_2=cond,
                          max_weight=w.max(), max_weight_node=quad[np.argmax(w)],
                          max_weight_node_bricks=len(incident[quad[np.argmax(w)]]),
                          weight_l1=np.abs(w).sum(), parameter_error_mm=np.linalg.norm(w@p-target))
        tables['db3_faces'].append(values)
    return samples,incident


def operators(samples, incident, s, rule, angle):
    """Worst scalar perturbation per unit Frobenius error at each node or brick."""
    coeff = defaultdict(lambda: np.zeros((3,3)))
    phi = np.radians(angle)
    for f,a in zip(rule[:2],rule[2:]):
        frame,quad,w = samples[s,f]
        d = frame@[np.cos(phi), np.sin(phi)]
        for n,b in zip(quad,w):
            coeff[n] += a*b*np.outer(d,d)
    elem = defaultdict(lambda: np.zeros((3,3)))
    for n,mat in coeff.items():
        for e in incident[n]:
            elem[e] += mat/len(incident[n])
    return sum(np.linalg.norm(m) for m in coeff.values()), sum(np.linalg.norm(m) for m in elem.values())


def sample_series(samples):
    result = {(l,s,f):np.full((173,3),np.nan) for l in LAYOUTS for s,f in samples}
    for r in read(SAMPLES/'db3_surface.csv'):
        l,s,f = int(r['layout_deg']), int(r['station']), float(r['fraction_t'])
        j = int(r['sequence'])-46
        v = result[l,s,f]
        require(0<=j<173 and np.isnan(v[j,0]),'Repeated sample.')
        a,b,c,d,e,g = [float(r['S'+k+'_MPa']) for k in ('11','22','33','12','13','23')]
        frame = samples[s,f][0]
        out = frame.T @ np.array([[a,d,e],[d,b,g],[e,g,c]]) @ frame
        v[j] = out[0,0],out[1,1],out[0,1]
    require(all(np.isfinite(t).all() for t in result.values()),'Missing stress samples.')
    return result


def extrapolate(root, samples, incident, tables):
    from local_checks import tensors, WELD_GRID, winner

    stations = list(read(root/'Weld_Response/Data/Stations.csv'))
    history = sample_series(samples)
    config = json.loads((root/'Numerical_Tables/Fatigue_parameters.json').read_text(encoding='utf-8-sig'))
    p, = [v for v in config['definitions'] if v['population']=='weld' and v['curve']=='D']
    curve = p['knee_MPa'], 10.**p['log10_A'][0], 10.**p['log10_A'][1]
    angles = np.radians(WELD_GRID)
    basis = np.column_stack((np.cos(angles)**2, np.sin(angles)**2,
                             2*np.sin(angles)*np.cos(angles)))
    base = {(int(r['layout_deg']),float(r['spacing_deg'])):r for r in
            read(ROOT/'Results/weld_peaks.csv') if r['domain']=='omit_station_1'}
    bolt = {(int(r['layout_deg']),r['group']):float(r['damage']) for r in
            read(ROOT/'Results/bolt_peaks.csv') if r['case']=='all' and float(r['bending_factor'])==1.}
    for l in LAYOUTS:
        data = tensors(root,l,len(stations))
        for r in stations:
            s = int(r['station'])
            if r['hotspot']!=DETAIL or s not in range(1,5):
                continue
            method = r['method']
            rule = RULES[method]
            f1,f2,a,b = rule
            near,far = history[l,s,f1],history[l,s,f2]
            expected = data[int(r['site_id'])-1]
            err = np.abs(a*near+b*far-expected).max()
            require(err<1.e-7 and float(r['thickness_mm'])==9., 'Inconsistent projected tensor.')
            for delta,far_shift in ([(0.,0.)]+[(i/1000.,sign*i/1000.) for i in range(-50,51) if i for sign in [-1,1]] if s==1 else [(0.,0.)]):
                stress = a*(1.+delta)*near + b*(1.+far_shift)*far
                damage,span = project(stress[None],basis,curve)
                for step in (2.5,0.625,0.):
                    cols = np.flatnonzero(WELD_GRID%step==0 if step else WELD_GRID==0)
                    k = cols[np.argmax(damage[0,cols])]
                    phi = WELD_GRID[k]
                    value = damage[0,k]
                    key = dict(layout_deg=l,method=method,station=s,spacing_deg=step)
                    if delta==0.:
                        axis = basis[k]
                        trace = stress@axis
                        i,j = np.argmax(trace),np.argmin(trace)
                        u = (near[i]-near[j])@axis
                        v = (far[i]-far[j])@axis
                        ng,eg = operators(samples,incident,s,rule,phi)
                        tables['db3_recovery'].append(dict(
                            **key,max_component_error_MPa=err,angle_deg=phi,
                            high_state=STATES[i],low_state=STATES[j],
                            near_diff_MPa=u,far_diff_MPa=v,
                            near_term_MPa=a*u,far_term_MPa=b*v,
                            recovered_range_MPa=span[0,k],damage=value,
                            range_condition=(abs(a*u)+abs(b*v))/span[0,k],
                            sample_error_gain=abs(a)+abs(b),node_error_gain=ng,brick_error_gain=eg))
                    if s==1:
                        rival = base[l,step]
                        highest = max(value, float(rival['damage']))
                        control = winner(bolt[l,'main'],bolt[l,'side'],highest)
                        tables['db3_offset_test'].append(dict(
                            **key,near_factor=1.+delta,far_factor=1.+far_shift,
                            angle_deg=phi,damage=value,other_weld_damage=rival['damage'],
                            weld_site_id=r['site_id'] if value>float(rival['damage']) else rival['site_id'],
                            weld_damage=highest,control=control))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', default=ROOT.parent, type=type(ROOT))
    parser.add_argument('--output', required=True, type=type(ROOT))
    args = parser.parse_args()
    tables = defaultdict(list)
    x,cells = spatial_mesh(args.data_root,tables)
    samples,incident = check_sites(args.data_root,x,cells,tables)
    extrapolate(args.data_root,samples,incident,tables)
    write(args.output,tables)


if __name__ == '__main__':
    main()

