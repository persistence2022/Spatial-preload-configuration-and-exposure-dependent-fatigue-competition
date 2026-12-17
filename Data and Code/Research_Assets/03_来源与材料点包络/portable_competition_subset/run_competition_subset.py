from pathlib import Path
import csv, json, math

HERE = Path(__file__).resolve().parent
PACK = HERE
def read_unique(folder, name):
    paths=list((PACK/'02_source_data'/folder).rglob(name))
    assert len(paths)==1, (folder,name,paths)
    return json.loads(paths[0].read_text(encoding="utf-8-sig"))

def write_csv(name, rows):
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def winner(main,side,weld):
    v=(main,side,weld)
    top=max(v)
    if v.count(top)>1:
        return "tie"
    return ("main bolt","side bolt","weld")[v.index(top)]

base=read_unique('Fig02','hierarchical_competition_result.json')
spectrum=read_unique('Fig04','three_retention_spectrum_comparison.json')
uniform=read_unique('Fig03','uniform_to_180_competition.json')
spatial=read_unique('Fig03','000_to_180_competition.json')
rows=[]; max_error=0.0
keys=set()
for r in spectrum['rows']:
    key=(r['retention'],r['scenario'],r['branch'],r['loading_definition'])
    assert key not in keys;keys.add(key)
    M,S,B,W=(r[k] for k in ('main_D','side_D','all96_D','weld95_D'))
    assert all(math.isfinite(x) and x>0 for x in (M,S,B,W))
    assert B == max(M,S)
    c=math.log(B/W);e=abs(c-r['C']);max_error=max(max_error,e)
    assert e<1e-14
    cnormal=math.log(B/r['toe_normal_weld_D'])
    assert abs(cnormal-r['C_toe_normal'])<1e-14
    control=winner(M,S,W)
    rows.append(dict(retention=r['retention'],resistance=r['scenario'],branch=r['branch'],loading_definition=r['loading_definition'],main_D=M,side_D=S,all_bolt_D=B,weld_D=W,weld_normal_D=r['toe_normal_weld_D'],C_saved=r['C'],C_recomputed=c,all_bolt_to_weld_ratio=B/W,main_to_side_ratio=M/S,controlling_group=control,governing_bolt_group='main' if M>S else 'side',weight_sum=r['weight_sum']))
assert len(rows)==63
weighting=[]
for r in (1.0,.6,.3):
 for scenario in ('EC3','F1','W3'):
  for branch in ('descending','ascending'):
   a=next(x for x in rows if x['retention']==r and x['resistance']==scenario and x['branch']==branch and x['loading_definition']=='equal_bin')
   b=next(x for x in rows if x['retention']==r and x['resistance']==scenario and x['branch']==branch and x['loading_definition']=='source_counts')
   weighting.append(dict(retention=r,resistance=scenario,branch=branch,C_equal=a['C_saved'],C_count=b['C_saved'],delta_C_count_minus_equal=b['C_saved']-a['C_saved'],relative_bolt_to_weld_ratio=(b['all_bolt_to_weld_ratio']/a['all_bolt_to_weld_ratio']),control_equal=a['controlling_group'],control_counts=b['controlling_group']))
base_rows=[]
for r in base['states']:
 M,S,W=r['u_main'],r['u_side'],r['u_weld'];B=max(M,S)
 assert r['u_bolt']==B
 C=math.log(B/W);CM=math.log(M/W);H=math.log(B/M)
 assert abs(C-r['C_all_bolts'])<1e-14 and abs(C-(CM+H))<1e-14
 base_rows.append(dict(retention=r['nominal_retention'],main_u=M,side_u=S,weld_u=W,bolt_u=B,C=C,C_main=CM,H=H,bolt_to_weld_ratio=B/W,main_to_side_ratio=M/S,controller=winner(M,S,W)))
spatial_rows=[]
assert len(uniform)==len(spatial)==12
for u,s in zip(uniform,spatial):
 assert (u['resistance'],u['weld_definition'])==(s['resistance'],s['weld_definition'])
 assert u['after']==s['after']
 for layout,d in [('uniform',u['before']),('weak_45_deg',s['before']),('weak_225_deg',u['after'])]:
  assert d['B']==max(d['M'],d['S'])
  assert abs(math.log(d['B']/d['W'])-d['C_B'])<1e-14
  spatial_rows.append(dict(layout=layout,resistance=u['resistance'],weld_definition=u['weld_definition'],main_D=d['M'],side_D=d['S'],all_bolt_D=d['B'],weld_D=d['W'],C=d['C_B'],controller=winner(d['M'],d['S'],d['W'])))
write_csv('spectrum_competition_63.csv',rows)
write_csv('weighting_effect_18.csv',weighting)
write_csv('calibration_13_toe_hierarchy_3.csv',base_rows)
write_csv('spatial_resistance_competition_36.csv',spatial_rows)
