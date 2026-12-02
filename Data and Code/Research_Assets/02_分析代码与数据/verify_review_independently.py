
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import csv, hashlib, json, math, zipfile, io
ROOT=Path(__file__).resolve().parent
def rows(p):
    return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
C=rows(ROOT/'results/formal/cases.csv')
E=rows(ROOT/'results/formal/selective_group_perturbations.csv')
worst=0.0; possible_checks=0; corners=0; all_order_cross_group=True
for r in E:
    v=[float(C[int(r['case_index'])-1][k]) for k in ('main','side','weld')]
    e=float(r['epsilon']);model=r['model']
    if model=='shared':
        vv=[[x*(1+s*e) for x in v] for s in (-1,1)]
    else:
        active={'independent':range(3),'main_only':(0,),'side_only':(1,),'weld_only':(2,)}[model]
        vv=[]
        for signs in product((-1,1),repeat=len(active)):
            z=v.copy()
            for i,s in zip(active,signs):z[i]*=1+s*e
            vv.append(z)
    cc=[math.log(max(z[0],z[1])/z[2]) for z in vv]
    worst=max(worst,abs(min(cc)-float(r['C_lower'])),abs(max(cc)-float(r['C_upper'])))
    for i,k in enumerate(('main_possible','side_possible','weld_possible')):
        assert bool(int(r[k]))==any(z[i]==max(z) for z in vv),(r,k)
        possible_checks+=1
    assert bool(int(r['ambiguous']))==(min(cc)<=0<=max(cc)),r
    corners+=len(vv)
assert worst<2e-14,worst
                                                                        
                                                                        
T=rows(ROOT/'data/spectrum_competition_63.csv')
groups={}
for r in T:groups.setdefault((r['retention'],r['branch'],r['loading_definition']),[]).append(r)
assert len(groups)==21
assert all(len({(r['weld_D'],r['weld_normal_D']) for r in rr})==1 for rr in groups.values())
I=rows(ROOT/'results/formal/interaction.csv');cancel=[]
for r in I:
    def bolt(res,branch,exposure):
        a=[x for x in T if float(x['retention'])==float(r['retention']) and x['resistance']==res and x['branch']==branch and x['loading_definition']==exposure]
        assert len(a)==1
        return max(float(a[0]['main_D']),float(a[0]['side_D']))
    route=math.log(bolt(r['resistance'],r['branch'],r['exposure'])/bolt('EC3',r['branch'],r['exposure']))
    anchor=math.log(bolt(r['resistance'],'actual_path','actual_pm5_block')/bolt('EC3','actual_path','actual_pm5_block'))
    direct=route-anchor
    cancel.append(dict(retention=r['retention'],resistance=r['resistance'],branch=r['branch'],exposure=r['exposure'],weld_definition=r['weld_definition'],direct_bolt_only_interaction=direct,saved_interaction=float(r['difference_in_differences']),difference=direct-float(r['difference_in_differences'])))
cancel_max=max(abs(r['difference']) for r in cancel);assert cancel_max<2e-14
with (ROOT/'validation/weld_cancelling_interaction_check.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(cancel[0]));w.writeheader();w.writerows(cancel)
                                                                        
                                                                          
                                                                               
active_checks=[]
for i,r in enumerate(C,1):
    v=[float(r[k]) for k in ('main','side','weld')]
    order=sorted(range(3),key=lambda k:v[k],reverse=True)
    all_order_cross_group &= (2 in order[:2])
    for e in (0,.01,.025,.05,.1,.2,.4,.6,.8):
        b=max(v[:2]);ev=[F.from_float(x) for x in v];ee=F.from_float(e)
        low3=max(ev[0]*(1-ee),ev[1]*(1-ee))/(ev[2]*(1+ee))
        high3=max(ev[0]*(1+ee),ev[1]*(1+ee))/(ev[2]*(1-ee))
        assert low3==F.from_float(b)*(1-ee)/(ev[2]*(1+ee))
        assert high3==F.from_float(b)*(1+ee)/(ev[2]*(1-ee))
        active=0 if v[0]>=v[1] else 1;other=1-active
        low_active=max(ev[active]*(1-ee),ev[other])/(ev[2]*(1+ee))
        high_active=max(ev[active]*(1+ee),ev[other])/(ev[2]*(1-ee))
        active_checks.append(dict(case_index=i,epsilon=e,held_runner_up_changes_lower=(low_active!=low3),held_runner_up_changes_upper=(high_active!=high3)))
assert all_order_cross_group
with (ROOT/'validation/active_bolt_held_runner_up_check.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(active_checks[0]));w.writeheader();w.writerows(active_checks)
                                                                             
S=ROOT.parent/'03_来源与材料点包络';raw=S/'frozen_pointwise_inputs.zip'
with zipfile.ZipFile(raw) as z:
    source=list(csv.DictReader(io.StringIO(z.read('spectrum_My_11p7m_final_20y.csv').decode('utf-8-sig'))))
counts=[F(r['count']) for r in source if F(r['count'])>0];total=sum(counts,F());n=len(counts)
weights=[x/total for x in counts];tv=sum((abs(x-F(1,n)) for x in weights),F())/2
assert sum(weights,F())==1
ev=json.loads((ROOT/'data/spectrum_distance_evidence.json').read_text('utf8'))
assert F(ev['total_variation_source_to_uniform_exact'])==tv
assert F(ev['total_count_exact'])==total
assert ev['positive_bins']==n
for t in (F(0),F(1,10),F(1,2),F(9,10),F(999999,1000000),F(1)):
    direct=sum((abs(t*p+(1-t)/n-p) for p in weights),F())/2
    assert direct==(1-t)*tv
switch=rows(ROOT/'data/spectrum_distance_switches.csv')
for r in switch:assert F(r['TV_from_source_exact'])==(1-F(r['lambda_exact']))*tv
out=dict(passed=True,interval_rows=len(E),independently_enumerated_corners=corners,
    possible_controller_checks=possible_checks,max_log_interval_difference=worst,
    numerical_implementation_comparison_absolute_limit=2e-14,
    every_case_top_two_groups_include_weld=all_order_cross_group,
    exact_three_group_vs_aggregated_bolt_checks=len(active_checks)*2,
    active_only_lower_bound_changes_by_epsilon={str(e):sum(r['held_runner_up_changes_lower'] for r in active_checks if r['epsilon']==e) for e in sorted({r['epsilon'] for r in active_checks})},
    active_only_upper_bound_changes=sum(r['held_runner_up_changes_upper'] for r in active_checks),
    exact_weight_checks=6,exact_internal_switch_distance_checks=len(switch),
    source_to_uniform_total_variation_exact=str(tv),
    route_groups_with_identical_weld_words=len(groups),weld_cancelling_interaction_checks=len(cancel),max_weld_cancellation_difference=cancel_max,
    scientific_interpretation='Deterministic sensitivity of related simulation evaluations. Numerical comparison limit is not a solver bound, probability, confidence interval, or physical equivalence criterion.',
    bindings={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'results/formal/cases.csv',ROOT/'results/formal/selective_group_perturbations.csv',ROOT/'data/spectrum_distance_evidence.json',Path(__file__)]})
(ROOT/'validation/review_independent_verification.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out))
