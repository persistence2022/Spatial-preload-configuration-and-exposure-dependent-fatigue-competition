
from pathlib import Path
import csv,json,math,hashlib,itertools,datetime
R=Path(__file__).resolve().parent
def read(n):
 a=list(csv.DictReader((R/'data'/n).open(encoding='utf-8-sig')))
 for row in a:
  for k,v in row.items():
   try:row[k]=float(v)
   except ValueError:pass
 return a
T=read('spectrum_competition_63.csv');S=read('spatial_resistance_competition_36.csv')
U=[];Q=[];P=[];B=[];I=[];W=[];H=[];A=[]
def one(rows,**kw):
 out=[r for r in rows if all(r[k]==v for k,v in kw.items())];assert len(out)==1,(kw,len(out));return out[0]
def sign(v):return (v>0)-(v<0)
for a in T:
 for wd,w in [('sector',a['weld_D']),('normal',a['weld_normal_D'])]:
  U.append(dict(retention=a['retention'],resistance=a['resistance'],branch=a['branch'],exposure=a['loading_definition'],weld_definition=wd,main=a['main_D'],side=a['side_D'],weld=w,C=math.log(max(a['main_D'],a['side_D'])/w),margin=abs(max(a['main_D'],a['side_D'])-w)/(max(a['main_D'],a['side_D'])+w)))
 c1=math.log(a['all_bolt_D']/a['weld_D']);c2=math.log(a['all_bolt_D']/a['weld_normal_D'])
 W.append(dict(retention=a['retention'],resistance=a['resistance'],branch=a['branch'],exposure=a['loading_definition'],C_sector=c1,C_normal=c2,delta_C=c2-c1,flip=sign(c1)!=sign(c2)))
for a in [u for u in U if u['retention']==1]:
 keys={k:a[k] for k in ['resistance','branch','exposure','weld_definition']};b=one(U,retention=.3,**keys);m=one(U,retention=.6,**keys)
 gm=b['main']/a['main'];gs=b['side']/a['side'];gb=max(b['main'],b['side'])/max(a['main'],a['side']);gw=b['weld']/a['weld'];dc=b['C']-a['C']
 Q.append(dict(**keys,C100=a['C'],C060=m['C'],C030=b['C'],Gmain=gm,Gside=gs,Gbolt=gb,Gweld=gw,log_main=math.log(gm),minus_log_weld=-math.log(gw),envelope_shift=math.log(gb/gm),delta_C=dc,flip=sign(a['C'])!=sign(b['C']),nonmonotonic=not(a['C']<=m['C']<=b['C'] or a['C']>=m['C']>=b['C'])))
for a in [s for s in S if s['layout']=='weak_45_deg']:
 keys={k:a[k] for k in ['resistance','weld_definition']};b=one(S,layout='weak_225_deg',**keys);ca=math.log(a['all_bolt_D']/a['weld_D']);cb=math.log(b['all_bolt_D']/b['weld_D']);d=cb-ca
 P.append(dict(**keys,C45=ca,C225=cb,delta_C=d,minimum_worst_absolute_C_error=abs(d)/2,minimum_mean_squared_C_error=d*d/4,Gmain=b['main_D']/a['main_D'],Gside=b['side_D']/a['side_D'],Gweld=b['weld_D']/a['weld_D'],Gnode=max(b['main_D'],b['side_D'],b['weld_D'])/max(a['main_D'],a['side_D'],a['weld_D'])))
 for g in ['main_D','side_D','weld_D']:
  dl=math.log(b[g]/a[g]);B.append(dict(**keys,response=g,log_ratio=dl,minimum_worst_log_error=abs(dl)/2,minimax_multiplicative_factor=math.exp(abs(dl)/2)))
for n,a in enumerate(U,1):
 for e in [.01,.025,.05,.1,.2]:
                                                                                     
  bb=max(a['main'],a['side']);vv=[math.log(bb*(1+eb)/(a['weld']*(1+ew))) for eb,ew in itertools.product([-e,e],repeat=2)]
  lo,hi=min(vv),max(vv);cl='bolt' if lo>0 else 'weld' if hi<0 else 'ambiguous'
  H.append(dict(case_index=n,epsilon=e,C_lower=lo,C_upper=hi,robust_class=cl))
for a in [u for u in U if u['resistance']!='EC3']:
 base=one(U,retention=a['retention'],resistance='EC3',branch=a['branch'],exposure=a['exposure'],weld_definition=a['weld_definition'])
 anchor=one(U,retention=a['retention'],resistance=a['resistance'],exposure='actual_pm5_block',weld_definition=a['weld_definition'])
 anchor0=one(U,retention=a['retention'],resistance='EC3',exposure='actual_pm5_block',weld_definition=a['weld_definition'])
 s=a['C']-base['C'];f=anchor['C']-anchor0['C'];I.append(dict(**{k:a[k] for k in ['retention','resistance','branch','exposure','weld_definition']},relative_to_EC3=s,block_reference_shift=f,difference_in_differences=s-f))
for a in [u for u in U if u['branch']=='descending']:
 keys={k:a[k] for k in ['retention','resistance','exposure','weld_definition']};b=one(U,branch='ascending',**keys)
 A.append(dict(**keys,Cdesc=a['C'],Casc=b['C'],delta_C=b['C']-a['C'],log_main_ratio=math.log(b['main']/a['main']),log_side_ratio=math.log(b['side']/a['side']),log_weld_ratio=math.log(b['weld']/a['weld'])))
expected=dict(cases=U,preload_pairs=Q,spatial_pairs=P,mean_model_bounds=B,interaction=I,weld_definition=W,stress_test=H,branches=A)
actual=json.loads((R/'results/formal/full_precision.json').read_text('utf8'));errors=[];count=0;numeric=0;maxabs=0
for name,rows in expected.items():
 obs=actual[name];assert len(obs)==len(rows),(name,len(obs),len(rows))
 for n,(a,b) in enumerate(zip(rows,obs)):
  assert set(a)==set(b),(name,n,set(a),set(b))
  for k,v in a.items():
   count+=1
   if isinstance(v,bool) or isinstance(v,str):
    if v!=b[k]:errors.append([name,n,k,v,b[k]])
   else:
    numeric+=1;d=abs(v-b[k]);maxabs=max(maxabs,d)
    if d>2e-12*max(1,abs(v)):errors.append([name,n,k,v,b[k]])
assert not errors,errors[:10]
                                                                                        
bound_check=[]
for p in P:
 x,y=p['C45'],p['C225'];mid=(x+y)/2
 assert abs(max(abs(x-mid),abs(y-mid))-p['minimum_worst_absolute_C_error'])<1e-14
 assert abs(((x-mid)**2+(y-mid)**2)/2-p['minimum_mean_squared_C_error'])<1e-14
 bound_check.append(True)
counts={e:{s:sum(h['epsilon']==e and h['robust_class']==s for h in H) for s in ['bolt','weld','ambiguous']} for e in [.01,.025,.05,.1,.2]}
summary={'timestamp':datetime.datetime.now().astimezone().isoformat(),'tables':{k:len(v) for k,v in expected.items()},'all_fields_checked':count,'numeric_fields_checked':numeric,'max_absolute_difference':maxabs,'relative_implementation_tolerance':2e-12,'mismatches':errors,'corner_checks':len(H)*4,'sharp_bound_checks':len(bound_check),'independence_scope':'Independent implementation only; same inherited deterministic simulation aggregates. No external specimen or new holdout validation.','new_findings':{'C_mean_only_worst_error_bound_min':min(p['minimum_worst_absolute_C_error'] for p in P),'C_mean_only_worst_error_bound_max':max(p['minimum_worst_absolute_C_error'] for p in P),'main_multiplicative_lower_bound_min':min(b['minimax_multiplicative_factor'] for b in B if b['response']=='main_D'),'main_multiplicative_lower_bound_max':max(b['minimax_multiplicative_factor'] for b in B if b['response']=='main_D'),'interaction_abs_max':max(abs(i['difference_in_differences']) for i in I),'weld_definition_flips':sum(w['flip'] for w in W),'branch_delta_C_abs_max':max(abs(a['delta_C']) for a in A),'perturbation_counts':counts,'preload_main_growth_all':all(q['Gmain']>1 for q in Q),'preload_C_increases':sum(q['delta_C']>0 for q in Q),'preload_flips':sum(q['flip'] for q in Q)}}
out=R/'validation';out.mkdir(exist_ok=True)
(out/'independent_python_verification.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8')
(out/'python_full_precision.json').write_text(json.dumps(expected,ensure_ascii=False),encoding='utf8')
print(json.dumps(summary,ensure_ascii=False))
