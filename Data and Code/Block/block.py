"""Extract fixed-point ranges and rainflow damage maxima for the high-amplitude block."""
import argparse,sys,math,csv
from pathlib import Path
from collections import defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'Load_domain'))
from histories import check,rows,parameters,BOLT_CURVES,WELDS
from fatigue import Curve, rainflow
from cycle_inputs import Population,raw_sections,raw_welds,time_axis,contact
def write(folder,name,rows):
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/(name+'.csv')).open('w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def winner(values):
    k=sorted(values,key=values.get,reverse=True)
    x,y=[values[q]for q in k[:2]]
    return k[0] if x>y else 'tie',(x-y)/(x+y)

def score(hist,law):
    return math.fsum(law.damage(rainflow(v)) for v in hist)
def bounds(h,law):
    s=np.ptp(h,axis=1)
    variation=np.abs(np.diff(h,axis=1)).sum(axis=1)
    cap=np.minimum(s**2*law.c3,s**4*law.c5)
    cap[s<law.cutoff]=0.
    return cap*(variation/2)
def record(pop,k,window,span,peak,idx,curve):
    return dict(layout_deg=k,window=window,population=pop.name,curve=curve,**pop.point(idx),
                range_MPa=span,power_law_input_MPa=span*pop.multiplier(idx),damage=peak)
def evaluate(pop,k,windows,q,params,out):
    curves=['D'] if not pop.bolt else list(BOLT_CURVES)
    laws={curve:Curve(params[pop.name if pop.bolt else 'weld',curve]) for curve in curves}
    for window,(begin,end)in windows.items():
        intervals=[(begin,end)]
        top_raw,top_adj,index_raw,index_adj=-1.,-1.,None,None
        ups={curve:np.zeros(pop.total)for curve in curves}
        def series(i):return [pop.stress(i)[a:b+1]*pop.multiplier(i) for a,b in intervals]
        for a in range(0,len(pop.raw),32):
            b=min(a+32,len(pop.raw));left=a*len(pop.angles);right=b*len(pop.angles)
            H=np.einsum('ijk,kl->ilj',pop.raw[a:b,begin:end+1],pop.proj,order='C')
            raw=H.reshape(right-left,-1)
            f=np.repeat(pop.factor[a:b],len(pop.angles))
            span=np.ptp(raw,axis=1)
            if span.max()>top_raw:top_raw,index_raw=span.max(),left+int(span.argmax())
            if (span*f).max()>top_adj:top_adj,index_adj=(span*f).max(),left+int((span*f).argmax())
            for x,y in intervals:
                adjusted=raw[:,x-begin:y-begin+1]*f[:,None]
                for name,law in laws.items():ups[name][left:right]+=bounds(adjusted,law)
        for mode,i in [('raw',index_raw),('corrected',index_adj)]:
            h=pop.stress(i)[begin:end+1]
            out['ranges'].append(dict(layout_deg=k,window=window,population=pop.name,selection=mode,**pop.point(i),
                                range_MPa=np.ptp(h),corrected_MPa=np.ptp(h)*pop.multiplier(i),q_min_stress=q[begin+h.argmin()],q_max_stress=q[begin+h.argmax()]))
        for name,law in laws.items():
            U=ups[name]
            check(np.isfinite(U).all(),'Bound')
            best=-1.;cnt=0
            while cnt<len(U):
                i=int(U.argmax())
                if U[i] < best*(1-1e-9):break
                value=score(series(i),law)
                check(value<=U[i]*(1+1e-8),'Damage bound')
                if value>best:best,idx=value,i
                U[i]=-1.;cnt+=1
            check(best>0.,'Zero damage maximum')
            h=pop.stress(idx)[begin:end+1]
            out['peaks'].append(dict(**record(pop,k,window,np.ptp(h),best,idx,name),points=pop.total,exact=cnt,remaining_bound=max(0.,max(U))))
        fixed={'main':[('main_04 element 40',-142.5),('main_16 element 160',-2.5),('main_21 element 210',-162.5)],'side':[('side_59 element 590',57.5)]}
        for label,angle in fixed.get(pop.name,[]):
            idx=pop.index(label,angle)
            h=pop.stress(idx)[begin:end+1]
            a=begin+int(np.argmax(h));b=begin+int(np.argmin(h))
            p=pop.raw[idx//len(pop.angles)]@pop.proj[:,idx%len(pop.angles)]
            axial=pop.raw[idx//len(pop.angles),:,0]*pop.proj[0,idx%len(pop.angles)]
            for name,law in laws.items():
                out['fixed'].append(dict(**record(pop,k,window,np.ptp(h),score(series(idx),law),idx,name),q_high=q[a],q_low=q[b],axial_MPa=axial[a]-axial[b],bending_MPa=np.ptp(h)-(axial[a]-axial[b])))
            if window=='cycle_1':
                for ix,val in enumerate(p):
                    out['histories'].append(dict(layout_deg=k,point=label,angle_deg=angle,index=ix,q=q[ix],stress_MPa=val,axial_MPa=axial[ix],bending_MPa=val-axial[ix]))
def main(root,target):
    params=parameters(root)
    out=defaultdict(list)
    src={45:root,225:root}
    for k,folder in src.items():
        start,q,windows,ends=time_axis(folder,k)
        areas,geometry=contact(folder,k,ends)
        out['opening'].extend(areas)
        if k==45:previous=geometry
        else:check(previous==geometry,'Contact domain')
        for method,groups in [(raw_sections,('main','side')),(raw_welds,WELDS)]:
            data=method(folder,k,start,len(q))
            for group in groups:
                print(k,group,flush=True)
                evaluate(Population(data,group,params),k,windows,q,params,out)
    graph={(v['window'],v['layout_deg'],v['population'],v['curve']):v for v in out['peaks']}
    mapped=list(rows(root/'Load_domain/Results/population_peaks.csv'))
    for (w,k,p,c),v in graph.items():
        if w!='cycle_1':continue
        for item in mapped:
            if (item['route'],int(item['layout_deg']),item['population'],item['curve'])!=('original_block',k,p,c):continue
            ratio=v['damage']/float(item['peak_damage'])
            same=item['location']==v['location'] and float(item['angle_deg'])==v['angle_deg']
            check(same and abs(ratio-1)<1e-11,'Block mismatch')
            out['comparison'].append(dict(window=w,layout_deg=k,population=p,curve=c,branch=item['branch'],block_damage=v['damage'],map_peak=item['peak_damage'],ratio=ratio,same_location_and_angle=same))
    check(len(out['comparison'])==(20),'Coverage')
    for w in windows:
        for c in BOLT_CURVES:
            for method in WELDS:
                entry=dict(window=w,resistance=c,weld=method)
                for k in src:
                    dmg={i:graph[w,k,i,c]['damage'] for i in ('main','side')}
                    dmg['weld']=graph[w,k,method,'D']['damage']
                    win,margin=winner(dmg)
                    for i,x in {**dmg,'winner':win,'tie_margin':margin,'C':math.log(max(dmg['main'],dmg['side'])/dmg['weld']),'joint':max(dmg.values())}.items():
                        entry[i+'_'+str(k)]=x
                entry.update(delta_C=entry['C_225']-entry['C_45'],main_ratio=entry['main_225']/entry['main_45'],joint_ratio=entry['joint_225']/entry['joint_45'])
                out['competition'].append(entry)
    for key,tab in out.items():write(target,key,tab)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    main(ROOT.parent,args.output)
