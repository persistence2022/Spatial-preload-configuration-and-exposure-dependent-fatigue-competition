from pathlib import Path
from fractions import Fraction as Q
import csv,json,math
O=Path(__file__).resolve().parent
ss=list(csv.DictReader((O/'pointwise_weight_mixture_envelope_segments.csv').open(encoding='utf-8-sig')))
def readgroup(job,branch,pop,sc):
 return [r for r in ss if (r['job'],r['branch'],r['population'],r['scenario'])==(job,branch,pop,sc)]
def getline(gr,t):
 r=next(r for r in gr if Q(r['lambda_start_exact'])<=t<=Q(r['lambda_end_exact']))
 d=int(r['common_denominator'])
 return Q(int(r['coefficient_intercept_integer']),d),Q(int(r['coefficient_slope_integer']),d)
def val(gr,t):a,b=getline(gr,t);return a+b*t
rs=[];grid=[]
for job in ['kk_r100_service','kk_r060','kk_r030']:
 for br in ['ascending','descending']:
  for sc in ['EC3','F1','W3']:
   for wp in ['weld','weld_normal']:
    mg=readgroup(job,br,'main',sc);sg=readgroup(job,br,'side',sc);wg=readgroup(job,br,wp,'D')
    v={Q(0),Q(1)}
    for r in mg+sg+wg:v.update([Q(r['lambda_start_exact']),Q(r['lambda_end_exact'])])
    verts=sorted(v)
                                                                                          
    for lo,hi in zip(verts,verts[1:]):
     mid=(lo+hi)/2;ma,mb=getline(mg,mid);sa,sb=getline(sg,mid)
     if mb!=sb:
      t=(sa-ma)/(mb-sb)
      if lo<t<hi:v.add(t)
    vv=sorted(v); records=[]
    for t in vv:
     M=val(mg,t);S=val(sg,t);W=val(wg,t);B=max(M,S)
     records.append((B/W,t,W-B))
    maxr,at,gap=max(records,key=lambda x:x[0]);minr,mint,_=min(records,key=lambda x:x[0])
    rs.append(dict(job=job,branch=br,resistance=sc,weld_definition=wp,vertices_tested=len(vv),all_lambda_weld_dominant=all(r[0]<1 for r in records),max_bolt_to_weld_ratio=float(maxr),max_C=math.log(float(maxr)),lambda_of_max_C=float(at),lambda_of_max_C_exact=str(at),min_bolt_to_weld_ratio=float(minr),min_C=math.log(float(minr)),lambda_of_min_C=float(mint),min_W_minus_B=float(min(r[2] for r in records))))
    for j in range(101):
     t=Q(j,100);M=val(mg,t);S=val(sg,t);W=val(wg,t);B=max(M,S)
     grid.append(dict(job=job,branch=br,resistance=sc,weld_definition=wp,lambda_=float(t),main_D=float(M),side_D=float(S),weld_D=float(W),C=math.log(float(B/W)),controller='weld' if W>B else 'main' if M>=S else 'side'))
for n,rr in [('continuous_weight_family_system_competition.csv',rs),('continuous_weight_family_system_grid.csv',grid)]:
 with (O/n).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
(O/'continuous_weight_family_system_verification.json').write_text(json.dumps(dict(cases=len(rs),weld_dominant_all_lambda=sum(r['all_lambda_weld_dominant'] for r in rs),total_exact_vertices=sum(r['vertices_tested'] for r in rs),maximum_C=max(r['max_C'] for r in rs),proof='Within the union of all population envelope segments, each candidate damage is affine. Weld-minus-bolt differences need only be tested at interval endpoints. Main/side crossing points are added for exact competition-index extrema. No continuous-weight conclusions are inferred from an evenly spaced plotting grid.',scope='Conditional normalized convex family between uniform positive-bin weights and archived source-count weights. Finite-block data and actual service chronology are not included.'),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(dict(cases=len(rs),weld_dominant_all_lambda=sum(r['all_lambda_weld_dominant'] for r in rs),maximum_C=max(r['max_C'] for r in rs),maxratio=max(r['max_bolt_to_weld_ratio'] for r in rs))))
