from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal, localcontext
import csv,io,zipfile,json,hashlib,ctypes

import os

def project_data_root():
 candidates=[]
 if os.environ.get('PAPER_DATA_ROOT'):candidates.append(Path(os.environ['PAPER_DATA_ROOT']))
 for folder in [Path(__file__).resolve().parent,*Path(__file__).resolve().parents]:
  candidates.extend([folder,folder/'Project_Standard'])
 for candidate in candidates:
  if (candidate/'Data and Code/Research_Assets/03_来源与材料点包络/frozen_pointwise_inputs.zip').is_file():return candidate
 raise FileNotFoundError('Project_Standard data not found. Set PAPER_DATA_ROOT to its directory.')

ROOT=project_data_root()
OUT=Path(__file__).resolve().parent
DATA=ROOT/'Data and Code/Research_Assets/03_来源与材料点包络'
GA=ROOT/'Data and Code/Graphical_Abstract/Artwork_Source'

class Memory(ctypes.Structure):
 _fields_=[('dwLength',ctypes.c_ulong),('dwMemoryLoad',ctypes.c_ulong),('ullTotalPhys',ctypes.c_ulonglong),('ullAvailPhys',ctypes.c_ulonglong),('ullTotalPageFile',ctypes.c_ulonglong),('ullAvailPageFile',ctypes.c_ulonglong),('ullTotalVirtual',ctypes.c_ulonglong),('ullAvailVirtual',ctypes.c_ulonglong),('ullAvailExtendedVirtual',ctypes.c_ulonglong)]
m=Memory();m.dwLength=ctypes.sizeof(m)
assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
assert (m.ullTotalPhys-m.ullAvailPhys)*100 <= m.ullTotalPhys*85
memory={'total_bytes':m.ullTotalPhys,'available_bytes':m.ullAvailPhys,'used_fraction':(m.ullTotalPhys-m.ullAvailPhys)/m.ullTotalPhys}

def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dec(x):
 with localcontext() as ctx:
  ctx.prec=60
  return str(Decimal(x.numerator)/Decimal(x.denominator))
def save(name,data):
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)

fm=json.loads((DATA/'frozen_pointwise_inputs_manifest.json').read_text('utf-8-sig'))
archive=DATA/'frozen_pointwise_inputs.zip'
assert sha(archive)==fm['archive_sha256']
index={e['zip_member']:e for e in fm['entries']}
with zipfile.ZipFile(archive) as z:
 def archived_rows(name):
  b=z.read(name);assert hashlib.sha256(b).hexdigest()==index[name]['sha256']
  return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
 counts=archived_rows('spectrum_My_11p7m_final_20y.csv')
 counts=[r for r in counts if F(r['count'])>0]
 K=len(counts);W=sum((F(r['count']) for r in counts),F())
 source_member='kk_r030_tower48_all1516/descending_main_point_accumulation.csv'
 source=archived_rows(source_member)

segments=[r for r in rows(GA/'exposure_segments.csv') if r['job']=='kk_r030' and r['branch']=='descending' and r['population']=='main' and r['scenario']=='W3']
summary=next(r for r in rows(GA/'exposure_summary.csv') if r['job']=='kk_r030' and r['branch']=='descending' and r['population']=='main' and r['scenario']=='W3')
assert len(segments)==2 and K==1516 and len(source)==34560
t=F(segments[0]['lambda_end_exact']);assert t==F(segments[1]['lambda_start_exact'])
points=[]
for label,r in zip(['A','B'],segments):
 ident=json.loads(r['fixed_point'])
 native=[s for s in source if all(s[k]==v for k,v in ident.items())]
 assert len(native)==1
 s=native[0]
 assert s['D_equal_bin_W3']==r['D_equal'] and s['D_weighted_W3']==r['D_count']
 a=F(s['D_equal_bin_W3'])/K;b=F(s['D_weighted_W3'])/W
 assert a==F(int(r['coefficient_intercept_integer']),int(r['common_denominator']))
 assert b-a==F(int(r['coefficient_slope_integer']),int(r['common_denominator']))
 points.append(dict(label=label,ident=ident,a=a,b=b,raw=s))

tests=0
for segment in segments:
 for q in [F(segment['lambda_start_exact']),F(segment['lambda_end_exact'])]:
  owner=next(p for p in points if p['ident']==json.loads(segment['fixed_point']))
  v=(1-q)*owner['a']+q*owner['b']
  for r in source:
   x=(1-q)*F(r['D_equal_bin_W3'])/K+q*F(r['D_weighted_W3'])/W
   assert v>=x
   tests+=1

matrix=[]
for p in points:
 u=(1-t)*p['a'];v=t*p['b']
 matrix.append({'point':p['label'],**p['ident'],'a_exact':str(p['a']),'a_decimal':dec(p['a']),'b_exact':str(p['b']),'b_decimal':dec(p['b']),'equal_part_exact':str(u),'source_part_exact':str(v),'equal_part_x1e12':dec(u*10**12),'source_part_x1e12':dec(v*10**12),'total_x1e12':dec((u+v)*10**12),'D_equal_bin_W3':p['raw']['D_equal_bin_W3'],'D_weighted_W3':p['raw']['D_weighted_W3']})
M=(1-t)*points[0]['a']+t*points[0]['b']
assert M==(1-t)*points[1]['a']+t*points[1]['b']
shortcut=(1-t)*max(p['a'] for p in points)+t*max(p['b'] for p in points)
over=(shortcut-M)/M
assert abs(float(over)-float(summary['global_max_relative_overestimate']))<1e-16
matrix_summary={'lambda_exact':str(t),'lambda_decimal':dec(t),'common_row_total_x1e12':dec(M*10**12),'column_maximum_sum_x1e12':dec(shortcut*10**12),'difference_x1e12':dec((shortcut-M)*10**12),'overestimate_percent':dec(over*100),'column_equal_owner':'A','column_source_owner':'B','K':K,'W_exact':str(W),'W_decimal':dec(W),'full_population_rows':len(source),'exact_endpoint_dominance_checks':tests,'comparison_scope':'Normalized equal-bin and source-count exposure mixture. Not chronological increments or a changing physical material point. Both physical points remain fixed. The convex combination of endpoint maxima combines different points.'}
save('fixed_point_contribution_matrix.csv',matrix)

plot=[]
ticks=sorted(set([F(9999,10000)+F(i,10000*80) for i in range(81)]+[t]))
for q in ticks:
 values=[(1-q)*p['a']+q*p['b'] for p in points]
 sh=(1-q)*max(p['a'] for p in points)+q*max(p['b'] for p in points)
 plot.append({'lambda_exact':str(q),'lambda':dec(q),'point_A_x1e12':dec(values[0]*10**12),'point_B_x1e12':dec(values[1]*10**12),'fixed_point_envelope_x1e12':dec(max(values)*10**12),'endpoint_shortcut_x1e12':dec(sh*10**12)})
save('fixed_point_envelope_detail.csv',plot)

spatial_path=ROOT/'Data and Code/Research_Assets/02_分析代码与数据/data/spatial_resistance_competition_36.csv'
spatial=rows(spatial_path)
selected=[r for r in spatial if r['layout'] in ['weak_45_deg','weak_225_deg'] and r['resistance']=='EC3' and r['weld_definition']=='weld_DNV_sector']
assert len(selected)==2
spatial_plot=[]
with localcontext() as ctx:
 ctx.prec=60
 for r in selected:
  dm,ds,dw=[Decimal(r[k]) for k in ['main_D','side_D','weld_D']]
  db=max(dm,ds);dn=max(dm,ds,dw);C=(db/dw).ln()
  assert abs(C-Decimal(r['C']))<Decimal('1e-14')
  spatial_plot.append({**r,'D_n':str(dn),'C_recomputed':str(C),'D_m_x1e6':str(dm*10**6),'D_s_x1e6':str(ds*10**6),'D_w_x1e6':str(dw*10**6),'D_n_x1e6':str(dn*10**6),'bolt_controller':'main' if dm>ds else 'side'})
 dC=Decimal(spatial_plot[1]['C_recomputed'])-Decimal(spatial_plot[0]['C_recomputed'])
 Gn=Decimal(spatial_plot[1]['D_n'])/Decimal(spatial_plot[0]['D_n'])
 spatial_summary={'comparison':'45 degree to 225 degree layouts, same mean and command histogram, EC3 bolts and DNV sector welds','delta_C':str(dC),'G_node':str(Gn),'node_change_percent':str(100*(Gn-1)),'main_bolt_damage_ratio':str(Decimal(selected[1]['main_D'])/Decimal(selected[0]['main_D'])),'population_controller':'weld in both layouts','bolt_subpopulation_controller':'side at 45 degrees, main at 225 degrees','interpretation':'The competition index moves toward bolt control while joint severity decreases. This selected EC3 case does not cross C=0.'}
save('spatial_population_example.csv',spatial_plot)

(OUT/'plot_values.json').write_text(json.dumps({'matrix':matrix_summary,'spatial':spatial_summary},ensure_ascii=False,indent=2),'utf-8')
print(json.dumps({'matrix':matrix_summary,'spatial':spatial_summary},ensure_ascii=False,indent=2))
