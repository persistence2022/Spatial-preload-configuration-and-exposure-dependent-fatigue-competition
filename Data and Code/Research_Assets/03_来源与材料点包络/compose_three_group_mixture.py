


from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import csv,json,math,hashlib
R=Path(__file__).resolve().parent
src=R/'pointwise_weight_mixture_envelope_segments.csv'
rows=list(csv.DictReader(src.open(encoding='utf-8-sig')))
groups=defaultdict(list)
for r in rows:
 a=F(int(r['coefficient_intercept_integer']),int(r['common_denominator']))
 b=F(int(r['coefficient_slope_integer']),int(r['common_denominator']))
 groups[(r['job'],r['branch'],r['population'],r['scenario'])].append((F(r['lambda_start_exact']),F(r['lambda_end_exact']),a,b,r['fixed_point']))

def active(lines,t):
 candidates=[x for x in lines if x[0]<=t<=x[1]]
 assert candidates
 best=max(candidates,key=lambda x:x[2]+x[3]*t)
 return best
def values(profile,t):return {g:active(lines,t)[2]+active(lines,t)[3]*t for g,lines in profile.items()}
def write(name,rr):
 with (R/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
segout=[];boundary=[];grid=[];summ=[];checks=0
for job in ['kk_r100_service','kk_r060','kk_r030']:
 for branch in ['ascending','descending']:
  for res in ['EC3','F1','W3']:
   for wd in ['weld','weld_normal']:
    identity={'job':job,'retention':{'kk_r100_service':1,'kk_r060':.6,'kk_r030':.3}[job],'branch':branch,'resistance':res,'weld_definition':wd}
    profile={'main':groups[(job,branch,'main',res)],'side':groups[(job,branch,'side',res)],'weld':groups[(job,branch,wd,'D')]}
    initial={F(0),F(1)}
    for ls in profile.values():
     for x in ls:initial.update(x[:2])
    initial=sorted(initial);knots=set(initial)
    for lo,hi in zip(initial,initial[1:]):
     mid=(lo+hi)/2;aa={g:active(ls,mid) for g,ls in profile.items()}
     for g,h in [('main','side'),('main','weld'),('side','weld')]:
      x,y=aa[g],aa[h];da=x[2]-y[2];db=x[3]-y[3]
      if db:
       t=-da/db
       if lo<t<hi:knots.add(t)
    knots=sorted(knots);segments=[]
    for lo,hi in zip(knots,knots[1:]):
     mid=(lo+hi)/2;vs=values(profile,mid);rank=sorted(vs,key=lambda g:vs[g],reverse=True);winner=rank[0]
     assert vs[winner]>0
     ties=[g for g in rank if vs[g]==vs[winner]]
                                                                                 
     for t in (lo,hi):
      vv=values(profile,t)
      assert vv[winner]>=max(vv.values());checks+=1
     segments.append((lo,hi,winner,','.join(ties)))
     segout.append(dict(identity,lambda_start=float(lo),lambda_end=float(hi),lambda_start_exact=str(lo),lambda_end_exact=str(hi),controlling_group=winner,tied_groups=','.join(ties),winning_fixed_point=active(profile[winner],mid)[4]))
    changes=[];bolt_weld=0
    for left,right in zip(segments,segments[1:]):
     if left[2]==right[2]:continue
     t=left[1];vv=values(profile,t);assert vv[left[2]]==vv[right[2]]==max(vv.values())
     category=('weld' in [left[2],right[2]])
     bolt_weld+=category
     changes.append(t)
     boundary.append(dict(identity,lambda_exact=str(t),lambda_=float(t),equal_bin_fraction=float(1-t),from_group=left[2],to_group=right[2],bolt_weld_change=bool(category),exact_equality_passed=True,common_damage_exact=str(vv[left[2]]),common_damage=float(vv[left[2]])))
    ts=set(knots)
    ts.update(F(j,200) for j in range(201))
    ts.update(1-F(1,10**k) for k in range(1,10))
    for t in sorted(ts):
     vv=values(profile,t);ub=max(vv['main'],vv['side']);uw=vv['weld'];un=max(ub,uw)
     grid.append(dict(identity,lambda_=float(t),equal_bin_fraction=float(1-t),main=float(vv['main']),side=float(vv['side']),weld=float(uw),bolt=float(ub),node=float(un),C=math.log(float(ub/uw)) if ub>0 and uw>0 else '',controlling_group=max(vv,key=vv.get)))
    v0=values(profile,F(0));v1=values(profile,F(1))
    summ.append(dict(identity,elementary_segments=len(segments),group_switches=len(changes),bolt_weld_switches=bolt_weld,equal_weight_controller=max(v0,key=v0.get),source_weight_controller=max(v1,key=v1.get),C_equal=math.log(float(max(v0['main'],v0['side'])/v0['weld'])),C_source=math.log(float(max(v1['main'],v1['side'])/v1['weld'])),node_source_over_equal=float(max(v1.values())/max(v0.values()))))
write('three_group_mixture_segments.csv',segout)
write('three_group_mixture_grid.csv',grid)
write('three_group_mixture_summary.csv',summ)
if boundary:write('three_group_mixture_boundaries.csv',boundary)
report={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'method':'Exact Fraction line intersections and interval endpoint dominance. Roots are exact relative to saved decimal inputs.','profiles':len(summ),'elementary_segments':len(segout),'interval_endpoint_dominance_checks':checks,'profiles_with_group_switch':sum(r['group_switches']>0 for r in summ),'profiles_with_bolt_weld_switch':sum(r['bolt_weld_switches']>0 for r in summ),'group_switch_boundaries':len(boundary),'bolt_weld_boundaries':sum(r['bolt_weld_change'] for r in boundary),'exact_boundary_equalities_passed':True,'new_FE_jobs':0,'scope':'Normalized equal-bin/source-count weight mixture of inherited memoryless mappings. A control boundary is not time to fracture, a measured preload threshold, or an annual failure probability.','maximum_source_to_equal_node_ratio':max(r['node_source_over_equal'] for r in summ),'minimum_source_to_equal_node_ratio':min(r['node_source_over_equal'] for r in summ)}
(R/'three_group_mixture_verified.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False))
