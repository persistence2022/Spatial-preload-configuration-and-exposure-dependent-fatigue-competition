from pathlib import Path
from fractions import Fraction as F
import csv,json,zipfile,hashlib,io,math
R=Path(__file__).resolve().parent;S=R.parent/'03_来源与材料点包络';D=R/'data'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def save(name,rr):
 with (D/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
fm=json.loads((S/'frozen_pointwise_inputs_manifest.json').read_text('utf8'));assert hashlib.sha256((S/'frozen_pointwise_inputs.zip').read_bytes()).hexdigest()==fm['archive_sha256']
with zipfile.ZipFile(S/'frozen_pointwise_inputs.zip') as z:b=z.read('spectrum_My_11p7m_final_20y.csv')
e=next(e for e in fm['entries'] if e['zip_member']=='spectrum_My_11p7m_final_20y.csv');assert hashlib.sha256(b).hexdigest()==e['sha256']
q=list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))));c=[F(x['count']) for x in q if F(x['count'])>0];N=len(c);W=sum(c,F());p=sorted([x/W for x in c],reverse=True);u=F(1,N);tv=sum((abs(x-u) for x in p),F())/2
cum=F();rr=[]
for k,x in enumerate(p,1):cum+=x;rr.append(dict(rank=k,bin_fraction=k/N,source_cumulative=float(cum),uniform_cumulative=k/N,source_probability=float(x)))
save('spectrum_distance_weights.csv',rr)
seg=rows(S/'pointwise_weight_mixture_envelope_segments.csv');groups={}
for x in seg:
 key=tuple(x[t] for t in ['job','branch','population','scenario']);groups.setdefault(key,[]).append(x)
def val(ls,t):return max((F(int(x['coefficient_intercept_integer']),int(x['common_denominator']))+F(int(x['coefficient_slope_integer']),int(x['common_denominator']))*t for x in ls if F(x['lambda_start_exact'])<=t<=F(x['lambda_end_exact'])))
out=[];switch=[]
for key,ls in groups.items():
 base=val(ls,F(1));assert base>0
 ts={F(0),F(1)}|{F(x['lambda_start_exact']) for x in ls}|{1-F(str(10**(-k/10))) for k in range(1,91)}
 for t in sorted(ts):out.append(dict(zip(['job','branch','population','scenario'],key),lambda_=float(t),TV_from_source=float((1-t)*tv),accumulation_over_source=float(val(ls,t)/base)))
 for x in ls:
  t=F(x['lambda_start_exact'])
  if t>0:switch.append(dict(zip(['job','branch','population','scenario'],key),lambda_exact=str(t),TV_from_source_exact=str((1-t)*tv),TV_from_source=float((1-t)*tv),accumulation_over_source=float(val(ls,t)/base)))
save('spectrum_distance_response.csv',out);save('spectrum_distance_switches.csv',switch)
summary=rows(S/'pointwise_weight_mixture_envelope_summary.csv');rr=[]
for x in summary:
 t=F(x['global_max_relative_lambda_exact']);rr.append(dict(job=x['job'],branch=x['branch'],population=x['population'],scenario=x['scenario'],TV_at_peak_gap=float((1-t)*tv),max_relative_gap=float(x['global_max_relative_overestimate']),switches=int(x['interior_switches'])))
save('spectrum_distance_gap.csv',rr)
report=dict(positive_bins=N,total_count_exact=str(W),total_variation_source_to_uniform_exact=str(tv),total_variation_source_to_uniform=float(tv),inverse_simpson_bin_count=float(1/sum((x*x for x in p),F())),largest_bin_share=float(p[0]),top10_share=float(sum(p[:10],F())),material_point_switches=len(switch),minimum_switch_TV=min(x['TV_from_source'] for x in switch),maximum_switch_TV=max(x['TV_from_source'] for x in switch),scientific_scope='Deterministic distance along two normalized weight vectors. Bin count or inverse concentration is not an independent specimen count. No general arbitrary-spectrum robustness or annual exposure claim.',sources={n:hashlib.sha256((S/n).read_bytes()).hexdigest() for n in ['frozen_pointwise_inputs.zip','pointwise_weight_mixture_envelope_segments.csv','pointwise_weight_mixture_envelope_summary.csv']})
(D/'spectrum_distance_evidence.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))
