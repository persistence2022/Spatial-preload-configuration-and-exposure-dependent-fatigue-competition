"""Recompute bolt and weld sensitivity on the saved +5, -5, +5 block."""
import argparse
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
LAYOUTS = (45, 225)
STATES = np.arange(46, 219)
BOLT_GRID = np.arange(-180., 180., 2.5)
WELD_GRID = np.arange(-96, 97) * 0.625
FACTORS = (0., 0.5, 0.6, 0.65, 0.7, 0.8, 0.9, 0.95, 0.98, 1., 1.02, 1.05, 1.1)
DETAIL = 'DB3_pipe_long_Bplus'
FIBRES = {'main_04': -142.5, 'main_16': 0., 'side_59': 57.5}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(filename):
    opener = gzip.open if filename.suffix == '.gz' else open
    with opener(filename, 'rt', newline='', encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)


def write(folder, tables):
    folder.mkdir(parents=True, exist_ok=True)
    require(not any(folder.iterdir()), 'Choose a new or empty output directory.')
    for name, rows in sorted(tables.items()):
        with (folder / (name + '.csv')).open('x', newline='', encoding='ascii') as f:
            w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
            w.writeheader()
            w.writerows(rows)


def states(root):
    bolt, weld = {}, {}
    for key, name, target in [('state', 'Bolt_Response/Inputs/States.csv.gz', bolt),
                              ('sequence', 'Weld_Response/Data/States.csv', weld)]:
        for r in read(root / name):
            i = int(r[key])
            if i == 0:
                continue
            k = int(r['layout_deg']), i
            require(k not in target, 'Duplicate frame.')
            target[k] = r['step'], int(r['frame']), float(r['step_time']), float(r['q'])
    expected = {(layout, i) for layout in LAYOUTS for i in STATES}
    require(set(bolt) == expected and bolt == weld, 'Frame mismatch.')
    for layout in LAYOUTS:
        q = np.array([bolt[layout, s][-1] for s in STATES])
        require(list(q[[0, 86, 172]]) == [5, -5, 5] and
                (np.diff(q[:87]) < 0).all() and (np.diff(q[86:]) > 0).all(), 'Unexpected load path.')


def cycles(values):
    """Collapse flat and monotone runs, then count ranges with residual halves."""
    turns = []
    for x in values:
        if turns and x == turns[-1]:
            continue
        if len(turns) >= 2 and (turns[-1] > turns[-2]) == (x > turns[-1]):
            turns[-1] = x
        else:
            turns.append(x)
    stack = []
    for x in turns:
        stack.append(x)
        while len(stack) >= 3:
            r = abs(stack[-2] - stack[-3])
            if r > abs(stack[-1] - stack[-2]):
                break
            if len(stack) == 3:
                yield r, 0.5
                stack.pop(0)
            else:
                yield r, 1.
                del stack[-3:-1]
    for x, y in zip(stack, stack[1:]):
        yield abs(y - x), 0.5


def rainflow_damage(history, curve):
    """One row per fixed location and angle, in MPa after thickness correction."""
    k, a, b = curve
    def unit(r):
        return np.where(r >= k, r**3/a, r**5/b)


    rising = history[:, 1:] > history[:, :-1]
    switches = rising[:, 1:] != rising[:, :-1]
    n = switches.sum(axis=1)
    first = history[:, 0]
    last = history[:, -1]
    pivot = history[np.arange(len(n)), np.argmax(switches, axis=1) + 1]
    pivot[n == 0] = last[n == 0]
    damage = 0.5 * (unit(np.abs(first - pivot)) + unit(np.abs(last - pivot)))
    for i in np.flatnonzero(n > 1):
        x = history[i, np.r_[True, switches[i], True]].tolist()
        damage[i] = math.fsum(w * (r**3/a if r >= k else r**5/b) for r, w in cycles(x))
    return damage


def project(series, basis, curve, thickness_factor=None):
    """Return full angle-by-site damage and uncorrected stress ranges in small batches."""
    damage = np.empty((len(series), len(basis)))
    span = np.empty_like(damage)
    for i in range(0, len(series), 16):
        chunk = series[i:i+16]
        x = np.einsum('nsk,ak->nas', chunk, basis)
        span[i:i+16] = np.ptp(x, axis=2)
        if thickness_factor is not None:
            x *= thickness_factor[i:i+16, None, None]
        d = rainflow_damage(x.reshape(-1, len(STATES)), curve)
        damage[i:i+16] = d.reshape(len(chunk), -1)
    require(np.isfinite(damage).all() and (damage >= 0).all(), 'Invalid damage.')
    return damage, span


def bolt_data(root):
    """Cross-check bolt and element identities against each layout's element roster."""
    identifiers = {}
    for layout in LAYOUTS:
        name = f'{layout}_bolt_pretension_mapping_verified.csv'
        paths = list((root / 'Research_Assets').glob('11*/source_snapshots/' + name))
        require(len(paths) == 1, 'Need one element roster per layout.')
        for r in read(paths[0]):
            bolt = r['bolt_id']
            labels = tuple(map(int, r['all_element_labels'].split(',')))
            require(len(labels) == 10 and labels == tuple(range(labels[0], labels[0]+10))
                    and int(r['n_elements']) == 10 and int(r['n_nodes']) == 11,
                    'Unexpected bolt discretisation.')
            key = (layout, bolt)
            require(key not in identifiers, 'Duplicate bolt.')
            identifiers[key] = r['instance'], labels
    names = sorted(k for l, k in identifiers if l == 45)
    require(len(names) == 96 and len(identifiers) == 192 and
            all(identifiers[45, b] == identifiers[225, b] for b in names), 'Bolt roster mismatch.')
    index = {}
    for i, b in enumerate(names):
        instance, elements = identifiers[45, b]
        for j, label in enumerate(elements):
            index[b, instance, label, 1] = i, j
    data = {l: np.full((96, 10, len(STATES), 3), np.nan) for l in LAYOUTS}
    for r in read(root / 'Bolt_Response/Inputs/Sections.csv.gz'):
        s = int(r['state'])
        if s == 0:
            continue
        i, j = index[r['bolt'], r['instance'], int(r['element']), int(r['ip'])]
        require(46 <= s <= 218, 'Unexpected section state.')
        trace = data[int(r['layout_deg'])][i, j, s-46]
        require(math.isnan(trace[0]), 'Repeated section record.')
        trace[:] = float(r['SF1_N']), float(r['SM1_Nmm']), float(r['SM2_Nmm'])
    require(all(np.isfinite(t).all() for t in data.values()), 'Missing section data.')
    for group, n in [('main', 24), ('side', 72)]:
        take = [i for i, b in enumerate(names) if b.startswith(group + '_')]
        require(len(take) == n, 'Unexpected population size.')
        labels = [(names[i], *identifiers[45, names[i]]) for i in take]
        for layout in LAYOUTS:
            yield layout, group, labels, data[layout][take]


def predict_ends(data, area, modulus, key, tables):
    """Predict each end from the eight interior sections at each saved state."""
    interior = data[:, 1:-1]
    z = np.arange(2., 10.) - 5.5
    slopes = np.einsum('bisk,i->bsk', interior, z) / (z @ z)
    centre = interior.mean(axis=1)
    recovered = data.copy()
    for j, distance in [(0, -4.5), (9, 4.5)]:
        estimate = centre.copy()
        estimate[:, :, 1:] += distance * slopes[:, :, 1:]
        recovered[:, j] = estimate
        delta = estimate - data[:, j]
        df = np.abs(delta[:, :, 0])
        dm = np.hypot(delta[:, :, 1], delta[:, :, 2])
        tables['end_prediction'].append(dict(
            **key, ordinal=j+1, bolt_states=df.size,
            peak_abs_force_error_N=df.max(), peak_moment_vector_error_Nmm=dm.max(),
            peak_axial_error_MPa=df.max()/area, peak_bending_error_MPa=dm.max()/modulus,
            peak_fibre_error_MPa=(df/area + dm/modulus).max()))
    return recovered


def bolt_results(root, params, tables):
    maxima = {}
    for layout, group, labels, data in bolt_data(root):
        key = dict(layout_deg=layout, group=group)
        p = params[group]
        area = p['effective_section']['fatigue_As_mm2']
        modulus = p['effective_section']['fatigue_Zs_mm3']
        curve = p['knee_MPa'], 10.**p['log10_A1'], 10.**p['log10_A2']
        phi = np.radians(BOLT_GRID)
        basis = np.column_stack((np.full(len(phi), 1./area), np.sin(phi)/modulus, -np.cos(phi)/modulus))

        def evaluate(series, factor):
            weights = basis.copy()
            weights[:, 1:] *= factor
            if factor == 0:
                weights = weights[:1]
            dmg, rng = project(series.reshape(-1, 173, 3), weights, curve)
            k = dmg.argmax(axis=1)
            row = np.arange(len(k))
            return tuple(v.reshape(-1, 10) for v in (dmg[row, k], rng[row, k], BOLT_GRID[k]))

        def record(case, factor, output, positions):
            d, span, angle = output
            i, column = np.unravel_index(np.argmax(d[:, positions]), (len(labels), len(positions)))
            j = positions[column]
            bolt, instance, elements = labels[i]
            row = dict(**key, case=case, bending_factor=factor,
                       sections=len(positions)*len(labels), bolt=bolt, instance=instance,
                       element=elements[j], ip=1, ordinal=j+1, angle_deg=angle[i, j] if factor else '',
                       stress_range_MPa=span[i, j], damage=d[i, j])
            maxima[layout, group, case, factor] = row
            tables['bolt_peaks'].append(row)

        for factor in FACTORS:
            output = evaluate(data, factor)
            record('all', factor, output, list(range(10)))
            if factor != 1.:
                continue
            d, span, angle = output
            for trim in range(1, 5):
                record(f'trim_{trim}', factor, output, list(range(trim, 10-trim)))
            for j in range(10):
                record(f'ordinal_{j+1}', factor, output, [j])
            for i, (bolt, instance, elements) in enumerate(labels):
                if bolt not in FIBRES:
                    continue
                k = int(np.flatnonzero(BOLT_GRID == FIBRES[bolt])[0])
                for j in range(10):
                    axial = data[i, j, :, 0]/area
                    bending = data[i, j, :, 1:] @ basis[k, 1:]
                    stress = axial + bending
                    hi, lo = np.argmax(stress), np.argmin(stress)
                    tables['bolt_profiles'].append(dict(
                        **key, bolt=bolt, instance=instance, element=elements[j], ip=1, ordinal=j+1,
                        fixed_angle_deg=BOLT_GRID[k], high_state=STATES[hi], low_state=STATES[lo],
                        axial_MPa=axial[hi]-axial[lo], bending_MPa=bending[hi]-bending[lo],
                        fixed_range_MPa=np.ptp(stress), fixed_damage=rainflow_damage(stress[None], curve)[0],
                        peak_angle_deg=angle[i, j], peak_range_MPa=span[i, j], peak_damage=d[i, j]))

        predicted = predict_ends(data, area, modulus, key, tables)
        record('predicted_ends', 1., evaluate(predicted, 1.), list(range(10)))

        avg = data[:, :, :, 1:].mean(axis=1, keepdims=True)
        for case, moments in [('mean_only', avg), ('variation_only', data[:, :, :, 1:]-avg)]:
            test = data.copy()
            test[:, :, :, 1:] = moments
            record(case, 1., evaluate(test, 1.), list(range(10)))
    return maxima


def locations(root, tables):
    stations = list(read(root / 'Weld_Response/Data/Stations.csv'))
    require([int(r['site_id']) for r in stations] == list(range(1, 2809)), 'Unexpected site IDs.')
    fields = [k for k in stations[0] if k not in ('site_id', 'method')]
    sets = {'DNV': {}, 'IIW': {}}
    for i, r in enumerate(stations):
        signature = tuple(r[k] for k in fields)
        group = sets[r['method']]
        require(signature not in group, 'Repeated station.')
        group[signature] = i
    dnv, iiw = sets['DNV'], sets['IIW']
    require(len(dnv) == 1396 and len(iiw) == 1412 and dnv.keys() < iiw.keys(),
            'Unexpected overlap of weld sites.')
    domain = {}
    for method, group in sets.items():
        domain[method, 'full'] = np.array(list(group.values()))
        domain[method, 'common'] = np.array(sorted(group[k] for k in dnv))
    extra = sorted(iiw[k] for k in iiw.keys()-dnv.keys())
    for i in extra:
        tables['iiw_only'].append(stations[i])
    j, = [i for i in extra if stations[i]['hotspot'] == DETAIL and stations[i]['station'] == '1']
    domain['IIW', 'omit_station_1'] = np.array([i for i in iiw.values() if i != j])
    return stations, domain, j


def tensors(root, layout, n):
    path = root / 'Weld_Response/Data' / f'Weld_tensors_{layout}.csv.gz'
    with gzip.open(path, 'rt', encoding='ascii') as f:
        a = np.loadtxt(f, delimiter=',', skiprows=1).reshape(173, n, 5)
    require(np.isfinite(a).all() and np.all(a[:, :, 0] == STATES[:, None])
            and np.all(np.sort(a[:, :, 1], axis=1) == np.arange(1, n+1)), 'Tensor IDs mismatch.')
    series = np.empty((n, 173, 3))
    series[a[:, :, 1].astype(int)-1, np.arange(173)[:, None]] = a[:, :, 2:]
    return series


def weld_results(root, params, tables):
    stations, domains, db = locations(root, tables)
    p = params['weld']
    curve = p['knee_MPa'], 10.**p['log10_A'][0], 10.**p['log10_A'][1]
    xyz = np.array([[float(r[k+'_mm']) for k in 'xyz'] for r in stations])
    t = np.array([float(r['thickness_mm']) for r in stations])
    scale = np.maximum(1., t/p['reference_thickness_mm']) ** p['thickness_exponent']
    phi = np.radians(WELD_GRID)
    basis = np.column_stack((np.cos(phi)**2, np.sin(phi)**2, 2*np.sin(phi)*np.cos(phi)))
    target = [i for i, r in enumerate(stations) if r['hotspot'] == DETAIL]
    maxima = {}
    for layout in LAYOUTS:
        series = tensors(root, layout, len(stations))
        dmg, span = project(series, basis, curve, scale)
        for step in (2.5, 0.625, 0.):
            mode = 'sector' if step else 'normal'
            cols = np.flatnonzero(WELD_GRID % step == 0 if step else WELD_GRID == 0)
            idx = cols[np.argmax(dmg[:, cols], axis=1)]
            peak = dmg[np.arange(len(stations)), idx]
            key = dict(layout_deg=layout, direction=mode, spacing_deg=step)

            def point(i):
                a = idx[i]
                r = stations[i]
                return dict(site_id=i+1, hotspot=r['hotspot'], station=int(r['station']),
                            angle_deg=WELD_GRID[a], stress_range_MPa=span[i, a], damage=peak[i])

            for (method, domain), subset in domains.items():
                ranked = subset[np.argsort(-peak[subset], kind='stable')]
                i, j = ranked[:2]
                row = dict(**key, method=method, domain=domain, stations=len(subset), **point(i),
                           next_site_id=j+1, next_hotspot=stations[j]['hotspot'],
                           next_station=stations[j]['station'], next_damage=peak[j],
                           tie_radius=(peak[i]-peak[j])/(peak[i]+peak[j]))
                tables['weld_peaks'].append(row)
                maxima[layout, method, domain, step] = row
            for i in target:
                r = stations[i]
                a = idx[db]
                tables['db3_profile'].append(dict(
                    **key, method=r['method'], **point(i),
                    distance_from_station_1_mm=np.linalg.norm(xyz[i]-xyz[db]),
                    at_station_1_angle_deg=WELD_GRID[a], same_angle_range_MPa=span[i, a],
                    same_angle_damage=dmg[i, a],
                    ratio_to_iiw_station_1=peak[i]/peak[db]))


            rival = maxima[layout, 'IIW', 'omit_station_1', step]
            x = basis[cols] @ series[db].T * scale[db]
            for h in (0.9, 0.94, 0.95, 0.97, 0.99, 0.995, 1., 1.005, 1.01, 1.02, 1.05, 1.1, 1.11):
                scores = rainflow_damage(x*h, curve)
                k = np.argmax(scores)
                winner = db+1 if scores[k] > rival['damage'] else rival['site_id']
                tables['db3_scaling'].append(dict(
                    **key, station_1_factor=h, station_1_angle_deg=WELD_GRID[cols[k]],
                    station_1_damage=scores[k], other_site_id=rival['site_id'],
                    other_damage=rival['damage'], governing_site_id=winner,
                    weld_damage=max(scores[k], rival['damage'])))
    return maxima


def winner(main, side, weld):
    d = dict(main=main, side=side, weld=weld)
    return '+'.join(k for k, v in d.items() if v == max(d.values()))


def compare(bolts, welds, tables):
    for row in tables['db3_scaling']:
        l = row['layout_deg']
        m = bolts[l, 'main', 'all', 1.]['damage']
        s = bolts[l, 'side', 'all', 1.]['damage']
        row['control'] = winner(m, s, row['weld_damage'])

    for l, group, case, factor in bolts:
        if l != 45 or group != 'main':
            continue
        for a, b, domain, step in welds:
            if a != 45:
                continue
            row = dict(case=case, bending_factor=factor, method=b,
                       direction='sector' if step else 'normal', spacing_deg=step, domain=domain)
            for layout in LAYOUTS:
                main = bolts[layout, 'main', case, factor]['damage']
                side = bolts[layout, 'side', case, factor]['damage']
                weld = welds[layout, b, domain, step]['damage']
                first, second = sorted([main, side, weld], reverse=True)[:2]
                fields = dict(main=main, side=side, weld=weld, control=winner(main, side, weld),
                              tie_radius=(first-second)/(first+second), C=math.log(max(main, side)/weld))
                row.update({key + '_' + str(layout): value for key, value in fields.items()})
            row.update(main_gain=row['main_225']/row['main_45'],
                       weld_change_pct=100*(row['weld_225']/row['weld_45']-1),
                       delta_C=row['C_225']-row['C_45'])
            tables['paired_control'].append(row)


def verify(root, bolts, welds):
    def close(x, y):
        require(math.isclose(float(x), float(y), rel_tol=1.e-10), 'Reference damage mismatch.')

    counts = [0, 0]
    for r in read(root / 'Bolt_Response/Results/Group_maxima.csv'):
        if r['curve'] == 'W3' and r['setting'] in ('full', 'axial_only'):
            factor = float(r['setting'] == 'full')
            row = bolts[int(r['layout_deg']), r['group'], 'all', factor]
            close(row['damage'], r['damage'])
            require(row['bolt'] == r['bolt'] and row['element'] == int(r['element']),
                    'Reference bolt mismatch.')
            if factor:
                close(row['angle_deg'], r['angle_deg'])
            counts[0] += 1
    for r in read(root / 'Weld_Response/Results/Weld_control_and_sampling.csv'):
        step = float(r['spacing_deg'])
        if r['saved_states'] == '173' and step in (0., 0.625, 2.5):
            row = welds[int(r['layout_deg']), r['method'], 'full', step]
            close(row['damage'], r['weld_damage'])
            close(row['angle_deg'], r['angle_deg'])
            close(row['next_damage'], r['next_other_station_damage'])
            require(row['site_id'] == int(r['site_id']), 'Reference weld station mismatch.')
            counts[1] += 1
    require(counts == [8, 12], 'Incomplete reference set.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', default=ROOT.parent, type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.data_root
    require(not args.output.exists() or not any(args.output.iterdir()), 'Choose new or empty output.')
    states(root)
    config = (root / 'Numerical_Tables/Fatigue_parameters.json').read_text(encoding='utf-8-sig')
    params = {p['population']: p for p in json.loads(config)['definitions'] if p['curve'] in ('D', 'W3')}
    tables = defaultdict(list)
    bolts = bolt_results(root, params, tables)
    welds = weld_results(root, params, tables)
    verify(root, bolts, welds)
    compare(bolts, welds, tables)
    write(args.output, tables)


if __name__ == '__main__':
    main()

