


from pathlib import Path
import csv, hashlib, json, math

HERE = Path(__file__).resolve().parent
PACK = HERE
def read_unique(folder, name):
    paths=list((PACK/'02_source_data'/folder).rglob(name))
    assert len(paths)==1, (folder,name,paths)
    p=paths[0]; raw=p.read_bytes()
    return json.loads(raw.decode('utf-8-sig')), {'path':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
def write_csv(name, rows):
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def save(name,data):
    (HERE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

base, base_ref=read_unique('Fig02','hierarchical_competition_result.json')
spectrum, spectrum_ref=read_unique('Fig04','three_retention_spectrum_comparison.json')
uniform, uniform_ref=read_unique('Fig03','uniform_to_180_competition.json')
spatial, spatial_ref=read_unique('Fig03','000_to_180_competition.json')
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
    control='main bolt' if M>max(S,W) else 'side bolt' if S>max(M,W) else 'weld'
    rows.append(dict(retention=r['retention'],resistance=r['scenario'],branch=r['branch'],loading_definition=r['loading_definition'],main_D=M,side_D=S,all_bolt_D=B,weld_D=W,weld_normal_D=r['toe_normal_weld_D'],C_saved=r['C'],C_recomputed=c,all_bolt_to_weld_ratio=B/W,main_to_side_ratio=M/S,controlling_group=control,governing_bolt_group='main' if M>S else 'side',weight_sum=r['weight_sum']))
assert len(rows)==63
weighting=[]
for r in (1.0,.6,.3):
 for scenario in ('EC3','F1','W3'):
  for branch in ('descending','ascending'):
   a=next(x for x in rows if x['retention']==r and x['resistance']==scenario and x['branch']==branch and x['loading_definition']=='equal_bin')
   b=next(x for x in rows if x['retention']==r and x['resistance']==scenario and x['branch']==branch and x['loading_definition']=='source_counts')
   weighting.append(dict(retention=r,resistance=scenario,branch=branch,C_equal=a['C_saved'],C_count=b['C_saved'],delta_C_count_minus_equal=b['C_saved']-a['C_saved'],relative_bolt_to_weld_ratio=(b['all_bolt_to_weld_ratio']/a['all_bolt_to_weld_ratio']),control_equal=a['controlling_group'],control_counts=b['controlling_group']))
reversals=[]
for a in [x for x in rows if x['loading_definition']=='actual_pm5_block']:
 for b in rows:
  if b['retention']==a['retention'] and b['resistance']==a['resistance'] and b['loading_definition']!='actual_pm5_block' and b['controlling_group']!=a['controlling_group']:
   reversals.append(dict(retention=a['retention'],resistance=a['resistance'],from_loading='actual_pm5_block',to_loading=b['loading_definition'],branch=b['branch'],from_controller=a['controlling_group'],to_controller=b['controlling_group'],from_C=a['C_saved'],to_C=b['C_saved']))
base_rows=[]
for r in base['states']:
 M,S,W=r['u_main'],r['u_side'],r['u_weld'];B=max(M,S)
 assert r['u_bolt']==B
 C=math.log(B/W);CM=math.log(M/W);H=math.log(B/M)
 assert abs(C-r['C_all_bolts'])<1e-14 and abs(C-(CM+H))<1e-14
 base_rows.append(dict(retention=r['nominal_retention'],main_u=M,side_u=S,weld_u=W,bolt_u=B,C=C,C_main=CM,H=H,bolt_to_weld_ratio=B/W,main_to_side_ratio=M/S,controller='main bolt' if M>max(S,W) else 'weld'))
spatial_rows=[]
assert len(uniform)==len(spatial)==12
for u,s in zip(uniform,spatial):
 assert (u['resistance'],u['weld_definition'])==(s['resistance'],s['weld_definition'])
 assert u['after']==s['after']
 for layout,d in [('uniform',u['before']),('weak_45_deg',s['before']),('weak_225_deg',u['after'])]:
  assert d['B']==max(d['M'],d['S'])
  assert abs(math.log(d['B']/d['W'])-d['C_B'])<1e-14
  spatial_rows.append(dict(layout=layout,resistance=u['resistance'],weld_definition=u['weld_definition'],main_D=d['M'],side_D=d['S'],all_bolt_D=d['B'],weld_D=d['W'],C=d['C_B'],controller='weld' if d['W']>d['B'] else 'main bolt' if d['M']>d['S'] else 'side bolt'))
write_csv('spectrum_competition_63.csv',rows)
write_csv('weighting_effect_18.csv',weighting)
write_csv('calibration_13_toe_hierarchy_3.csv',base_rows)
write_csv('spatial_resistance_competition_36.csv',spatial_rows)
save('competition_verified.json',dict(source_files=[base_ref,spectrum_ref,uniform_ref,spatial_ref],spectrum=dict(rows=rows,coverage=spectrum['coverage'],definitions=spectrum['definitions'],source_bins=spectrum['source_bin_count'],material_angle_step_deg=spectrum['material_angle_step_deg'],max_abs_C_recompute_error=max_error,source_count_all_weld_control=all(x['controlling_group']=='weld' for x in rows if x['loading_definition']=='source_counts'),all_mapped_cases_weld_control=all(x['controlling_group']=='weld' for x in rows if x['loading_definition']!='actual_pm5_block'),actual_calibration_control=[x for x in rows if x['loading_definition']=='actual_pm5_block'],reversals_vs_block=reversals,weighting_effects=weighting),calibration_13_toe=dict(scope=base['scope'],rows=base_rows),spatial=dict(rows=spatial_rows,shared_225_endpoint_exactly_identical=True),limitations=['Damage-based control is not observed fracture or a verified temporal first-failure sequence.','The 13-toe 95-station 5-degree data and 48-location 1396-station 2.5-degree data are independent evaluation scopes and are not pooled.','The historic field weld95_D in the 63-row archive denotes the 48-location coverage explicitly supplied by the same source.','Mapped spectra use frozen endpoint response branches and are not newly solved service histories.','Only equal-bin vs source-count comparison at fixed r, resistance and branch isolates count reweighting.','No zero replacement, interpolation, smoothing or added capacity scenario.'],new_finite_element_job=False))
print(json.dumps({'row_count':len(rows),'C_max_error':max_error,'reversal_count':len(reversals),'weighting_count':len(weighting),'output':str(HERE/'competition_verified.json')},ensure_ascii=True))
