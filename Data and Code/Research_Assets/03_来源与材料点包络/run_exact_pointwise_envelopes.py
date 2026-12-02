from pathlib import Path
from fractions import Fraction
from decimal import Decimal
import csv,json,math,hashlib,datetime,zipfile,io

O=Path(__file__).resolve().parent
JOBS=['kk_r100_service','kk_r060','kk_r030']
FM=json.loads((O/'frozen_pointwise_inputs_manifest.json').read_text(encoding='utf8'))
assert hashlib.sha256((O/'frozen_pointwise_inputs.zip').read_bytes()).hexdigest()==FM['archive_sha256']
Z=zipfile.ZipFile(O/'frozen_pointwise_inputs.zip')
INDEX={e['zip_member']:e for e in FM['entries']}
CACHE={}
def source_bytes(p):
 key=str(p).replace('\\','/')
 if key not in CACHE:
  e=INDEX[key];b=Z.read(e['zip_member'])
  assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256']
  CACHE[key]=b
 return CACHE[key]
def rows(p):
 return list(csv.DictReader(io.StringIO(source_bytes(p).decode('utf-8-sig'))))
def save(n,r):
 with (O/n).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def sha(p):return hashlib.sha256(source_bytes(p)).hexdigest()
br=rows('spectrum_My_11p7m_final_20y.csv')
br=[r for r in br if Fraction(r['count'])>0]
N=len(br);W=sum((Fraction(r['count']) for r in br),Fraction())
assert N==1516
sources=[];curves=[];segments=[];summary=[];lines_export=[]
def build_hull(records,pop,scen,job,branch,source,normal_only=False):
 d1='D_equal_bin_'+scen;dc='D_weighted_'+scen
 use=[r for r in records if not normal_only or Fraction(r['angle_deg'])==0]
                                                                                             
 keys=('bolt_id','instance','element','integration_point','angle_deg') if pop!='weld' else ('hotspot','station','thickness_mm','angle_deg')
 scale_exp=max(0,max(-Decimal(r[c]).as_tuple().exponent for r in use for c in (d1,dc)))
 scale=10**scale_exp
 ll=[]
 for r in use:
  de=Fraction(r[d1])*scale; dw=Fraction(r[dc])*scale
  assert de.denominator==dw.denominator==1
  a=de.numerator*W.numerator
  b=dw.numerator*N*W.denominator-a
  ident=json.dumps({k:r[k] for k in keys},sort_keys=True,ensure_ascii=False,separators=(',',':'))
  ll.append((b,a,ident,r[d1],r[dc]))
 denom=scale*N*W.numerator
                                                      
 ordered=sorted(ll,key=lambda x:(x[0],x[1],x[2]))
 uniq=[]
 for x in ordered:
  if uniq and uniq[-1][0]==x[0]:
   if x[1]>=uniq[-1][1]:uniq[-1]=x
  else:uniq.append(x)
 hull=[]; starts=[]
 for x in uniq:
  while hull:
   t=Fraction(hull[-1][1]-x[1],x[0]-hull[-1][0])
   if len(hull)==1 or t>starts[-1]:break
   hull.pop();starts.pop()
  starts.append(None if not hull else t);hull.append(x)
 cropped=[]
 for i,x in enumerate(hull):
  lo=max(Fraction(0),starts[i]) if starts[i] is not None else Fraction(0)
  hi=min(Fraction(1),starts[i+1]) if i+1<len(hull) else Fraction(1)
  if lo<hi and hi>0 and lo<1:cropped.append((lo,hi,x))
 label='weld_normal' if normal_only else pop
                                                                          
 min_margin=None;tests=0
 for lo,hi,x in cropped:
  for t in set((lo,hi)):
   best=x[1]*t.denominator+x[0]*t.numerator
   for v in ll:
    margin=best-v[1]*t.denominator-v[0]*t.numerator
    if margin<0:raise AssertionError(('hull',job,branch,label,scen,t,margin))
    tests+=1
    if min_margin is None or margin<min_margin:min_margin=margin
  segments.append(dict(job=job,retention={'kk_r100_service':1,'kk_r060':.6,'kk_r030':.3}[job],branch=branch,population=label,scenario=scen,lambda_start=float(lo),lambda_end=float(hi),lambda_start_exact=str(lo),lambda_end_exact=str(hi),fixed_point=x[2],D_equal=x[3],D_count=x[4],normalized_equal=float(Fraction(x[1],denom)),normalized_source=float(Fraction(x[1]+x[0],denom)),coefficient_intercept_integer=str(x[1]),coefficient_slope_integer=str(x[0]),common_denominator=str(denom),source_table=source))
 max0=max(x[1] for x in ll);max1=max(x[1]+x[0] for x in ll)
                                                                                                         
 errmax=Fraction();errlambda=None;griderr=0
 for j in range(1001):
  t=Fraction(j,1000)
  val=max(Fraction(x[1])+x[0]*t for x in hull)
  invalid=Fraction(max0)*(1-t)+Fraction(max1)*t
  err=invalid-val
  assert err>=0
  if err>errmax:errmax=err;errlambda=t
  if j%10==0:curves.append(dict(job=job,branch=branch,population=label,scenario=scen,lambda_=float(t),pointwise_then_max=float(val/denom),maxima_then_mix=float(invalid/denom),overestimate=float(err/denom),overestimate_relative=float(err/val) if val else 0))
                                                          
 exactmax=Fraction();exactat=Fraction(0);relative_max=Fraction();relative_at=Fraction(0)
 for lo,hi,x in cropped:
  for t in (lo,hi):
   val=Fraction(x[1])+x[0]*t
   invalid=Fraction(max0)*(1-t)+Fraction(max1)*t
   if invalid-val>exactmax:exactmax=invalid-val;exactat=t
   rel=(invalid-val)/val if val else Fraction()
   if rel>relative_max:relative_max=rel;relative_at=t
 emax=(Fraction(max0)*(1-exactat)+Fraction(max1)*exactat)-exactmax
 summary.append(dict(job=job,branch=branch,population=label,scenario=scen,point_rows=len(ll),source_table_sha256=sha(Path(source)),active_segments=len(cropped),interior_switches=sum(0<lo<1 for lo,hi,x in cropped),maxima_mix_max_absolute_overestimate=float(exactmax/denom),maxima_mix_relative_overestimate_at_max_gap=float(exactmax/emax) if emax else 0,max_gap_lambda=float(exactat),max_gap_lambda_exact=str(exactat),global_max_relative_overestimate=float(relative_max),global_max_relative_lambda=float(relative_at),global_max_relative_lambda_exact=str(relative_at),grid1001_absolute_gap_underestimate=float((exactmax-errmax)/denom),endpoint_dominance_integer_comparisons=tests,exact_vertex_dominance_passed=True))
 print(job,branch,label,scen,'points',len(ll),'segments',len(cropped),'gap',float(exactmax/denom),flush=True)
for job in JOBS:
 for branch in ['ascending','descending']:
  for pop,token in [('main','main'),('side','side'),('weld','weld95')]:
   p=(job+'_tower48_all1516')+'/'+branch+'_'+token+'_point_accumulation.csv'
   rr=rows(p);sources.append(dict(path=str(p),bytes=len(source_bytes(p)),sha256=sha(p),rows=len(rr)))
   for scen in (['D'] if pop=='weld' else ['EC3','F1','W3']):
    build_hull(rr,pop,scen,job,branch,str(p))
   if pop=='weld':build_hull(rr,pop,'D',job,branch,str(p),True)
save('pointwise_weight_mixture_envelope_segments.csv',segments)
save('pointwise_weight_mixture_envelope_grid.csv',curves)
save('pointwise_weight_mixture_envelope_summary.csv',summary)
(O/'pointwise_weight_mixture_source_manifest.json').write_text(json.dumps(dict(sources=sources,number_positive_bins=N,source_count_total_exact=str(W),source_count_total=float(W),weight_family='w_j(lambda)=(1-lambda)/1516+lambda*c_j/sum(c); 0<=lambda<=1',normalized_damage_unit='dimensionless Miner damage per common unit normalized mapped-excursion exposure',interpretation='Conditional two-weight-family exposure sensitivity, not temporal load mixing or an arbitrary-spectrum predictive kernel.',calculation='Exact integer/Fraction upper envelopes of saved decimal point accumulation columns, with exact dominance checks over all original lines at each segment endpoint.',limited_by='Original source fatigue/model precision, conditional memoryless interpolation, fixed recorded population and angular grid remain unchanged.',profiles=len(summary),segments=len(segments),profiles_with_control_switch=sum(r['interior_switches']>0 for r in summary),total_exact_comparisons=sum(r['endpoint_dominance_integer_comparisons'] for r in summary)),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('DONE',len(summary),len(segments),sum(r['interior_switches']>0 for r in summary))
