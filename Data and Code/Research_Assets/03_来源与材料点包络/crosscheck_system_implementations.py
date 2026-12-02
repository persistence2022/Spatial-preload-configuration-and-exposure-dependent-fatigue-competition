from pathlib import Path
from fractions import Fraction
import csv,json,math,hashlib
O=Path(__file__).resolve().parent
def read(n):return list(csv.DictReader((O/n).open(encoding='utf-8-sig')))
mine=read('continuous_weight_family_system_grid.csv');other=read('three_group_mixture_grid.csv')
def key(r):return (r['job'],r['branch'],r['resistance'],r['weld_definition'],Fraction(r['lambda_']))
idx={key(r):r for r in other}
mx=0.;rel=0.;matched=0;controls=0
for r in mine:
 x=idx[key(r)];matched+=1
 mx=max(mx,abs(float(r['C'])-float(x['C'])))
 for a,b in [('main_D','main'),('side_D','side'),('weld_D','weld')]:
  rel=max(rel,abs(float(r[a])-float(x[b]))/max(abs(float(r[a])),1e-300))
 controls+=r['controller']!=x['controlling_group']
assert mx<1e-12 and rel<1e-12 and controls==0
ss=read('continuous_weight_family_system_competition.csv');os=read('three_group_mixture_summary.csv')
ri={(r['job'],r['branch'],r['resistance'],r['weld_definition']):r for r in ss}
endpoint=[]
for r in os:
 k=(r['job'],r['branch'],r['resistance'],r['weld_definition'])
 for t,field in [('0','C_equal'),('1','C_source')]:
  a=next(x for x in mine if key(x)==k+(Fraction(t),))
  endpoint.append(abs(float(a['C'])-float(r[field])))
sources=['continuous_weight_family_system_grid.csv','three_group_mixture_grid.csv','continuous_weight_family_system_competition.csv','three_group_mixture_summary.csv']
report=dict(passed=True,independent_implementations=['verify_continuous_weight_family_competition.py','compose_three_group_mixture.py'],shared_input='Validated exact pointwise segment coefficients, original frozen point tables are validated separately.',matched_grid_comparisons=matched,max_abs_C_difference=mx,max_relative_damage_difference=rel,controller_mismatches=controls,endpoints=len(endpoint),max_abs_endpoint_C_difference=max(endpoint),all_36_families_group_switches_zero=all(int(r['group_switches'])==0 for r in os),source_sha256={n:hashlib.sha256((O/n).read_bytes()).hexdigest() for n in sources})
(O/'independent_system_implementations_crosscheck.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print(json.dumps(report,ensure_ascii=True)[:700])
                                                                 
p=O/'preload_and_geometry_contract.csv'; before=hashlib.sha256(p.read_bytes()).hexdigest(); rs=read(p.name)
for r in rs:
 assert Fraction(r['main_preload_N'])==Fraction({'kk_r100_service':'931000','kk_r060':'558600','kk_r030':'279300'}[r['job']]), r
assert hashlib.sha256(p.read_bytes()).hexdigest()==before
