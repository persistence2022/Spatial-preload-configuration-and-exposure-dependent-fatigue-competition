from pathlib import Path
from decimal import Decimal,localcontext
import csv,json,hashlib,math,collections
O=Path(__file__).resolve().parent;R=O.parent
source=R/'03_来源与材料点包络/fixed_controller_kernels_1516.csv'
identity=json.loads((O/'frozen_input_identity.json').read_text('utf8'))
expected=identity['kernel_sha256']
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
groups=collections.defaultdict(list)
for x in csv.DictReader(source.open(encoding='utf-8-sig')):
 if x['control_selected_under']=='source_counts':groups[tuple(x[k] for k in ['job','branch','population','scenario'])].append(x)
summary={tuple(x[k] for k in ['job','branch','population','scenario']):x for x in csv.DictReader((O/'group_concentration.csv').open(encoding='utf-8-sig'))}
reference={tuple(x[k] for k in ['job','branch','population','scenario']):x for x in csv.DictReader((R/'03_来源与材料点包络/fixed_controller_kernel_sum_verification.csv').open(encoding='utf-8-sig')) if x['weight_rule']=='source_counts'}
max_abs=0.;max_old_relative=0.;decimal_checks=0;normalized={}
with localcontext() as ctx:
 ctx.prec=60
 for key,rows in groups.items():
  rows=sorted(rows,key=lambda x:(int(x['source_row']),int(x['source_column'])))
  assert len(rows)==1516
  n=[Decimal(x['source_count']) for x in rows];k=[Decimal(x['damage_per_closed_mapped_excursion']) for x in rows]
  d=[a*b for a,b in zip(n,k)];N=sum(n);D=sum(d);p=[x/N for x in n];q=[x/D for x in d];normalized[key]=q
  sr=sorted(range(1516),key=lambda i:(-n[i],int(rows[i]['source_row']),int(rows[i]['source_column'])))
  dr=sorted(range(1516),key=lambda i:(-d[i],int(rows[i]['source_row']),int(rows[i]['source_column'])))
  cumulative=Decimal(0);n50=n90=None
  for rank,i in enumerate(dr,1):
   cumulative+=q[i]
   if n50 is None and cumulative>=Decimal('.5'):n50=rank
   if n90 is None and cumulative>=Decimal('.9'):n90=rank
  out=summary[key]
  assert int(out['bins_for_50_percent'])==n50 and int(out['bins_for_90_percent'])==n90
  checks={'damage_effective_bins':1/sum(x*x for x in q),'source_effective_bins':1/sum(x*x for x in p),
   'top16_source_count_share':sum(p[i] for i in sr[:16]),'top16_source_damage_share':sum(q[i] for i in sr[:16]),
   'top16_damage_share':sum(q[i] for i in dr[:16]),'source_to_damage_TV':sum(abs(a-b) for a,b in zip(p,q))/2,
   'source_share_of_top_damage90_bins':sum(p[i] for i in dr[:n90])}
  for name,value in checks.items():
   err=abs(float(value)-float(out[name]));max_abs=max(max_abs,err);assert err<=2e-12,(key,name,err);decimal_checks+=1
  err=abs(float(D)-float(reference[key]['sum_damage']))/float(D);max_old_relative=max(max_old_relative,err);assert err<=2e-12
 for row in csv.DictReader((O/'population_allocation_overlap.csv').open(encoding='utf-8-sig')):
  a=normalized[(row['job'],row['branch'],'main',row['scenario'])];b=normalized[(row['job'],row['branch'],'side',row['scenario'])];w=normalized[(row['job'],row['branch'],row['weld_definition'],'D')]
  for name,x,y in [('main_to_weld_TV',a,w),('side_to_weld_TV',b,w),('main_to_side_TV',a,b)]:
   value=sum(abs(u-v) for u,v in zip(x,y))/2;err=abs(float(value)-float(row[name]));assert err<=2e-12;max_abs=max(max_abs,err);decimal_checks+=1
  for name,x,y in [('main_weld_overlap',a,w),('side_weld_overlap',b,w)]:
   value=sum(min(u,v) for u,v in zip(x,y));err=abs(float(value)-float(row[name]));assert err<=2e-12;decimal_checks+=1
res=dict(passed=True,arithmetic='60-digit Decimal from untouched frozen source strings',groups=48,bins=1516,integer_coverage_checks=96,decimal_comparisons=decimal_checks,max_absolute_difference=max_abs,max_relative_difference_from_previously_verified_damage=max_old_relative,source_sha256=expected,comparison_limit=2e-12,limit_scope='Independent numerical implementation comparison, not solver or physical error.',new_FE_jobs=0)
(O/'independent_decimal_verified.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps(res,indent=2))
