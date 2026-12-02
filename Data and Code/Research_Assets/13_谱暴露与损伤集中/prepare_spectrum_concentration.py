from pathlib import Path
import collections,csv,ctypes,datetime,hashlib,json,math

R=Path(__file__).resolve().parent.parent
O=Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def put(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def csvout(name,rows):
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
class Mem(ctypes.Structure):
 _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in ['total','available','page_total','page_avail','virtual_total','virtual_avail','extended']]
m=Mem();m.length=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
assert (m.total-m.available)/m.total<=.85
source=R/'03_来源与材料点包络/fixed_controller_kernels_1516.csv'
index=R/'03_来源与材料点包络/fixed_controller_kernel_index.json'
groups=collections.defaultdict(list)
for row in csv.DictReader(source.open(encoding='utf-8-sig')):
 if row['control_selected_under']=='source_counts':
  key=tuple(row[k] for k in ['job','branch','population','scenario'])
  groups[key].append(row)
assert len(groups)==48 and {len(v) for v in groups.values()}=={1516}
keys=sorted(groups,key=lambda k:({'kk_r100_service':0,'kk_r060':1,'kk_r030':2}[k[0]],k[1],{'main':0,'side':1,'weld_normal':2,'weld95':3}[k[2]],k[3]))
original=O/'verified_dimensionless_bin_axes.csv'
identity=json.loads((O/'frozen_input_identity.json').read_text('utf8'))
assert sha(source)==identity['kernel_sha256'] and sha(original)==identity['axes_sha256']
axis={}
for row in csv.DictReader(original.open(encoding='utf-8-sig')):
 cell=(int(row['source_row']),int(row['source_column']))
 if cell in axis:break
 axis[cell]=[float(row['legacy_mean_Fx_kN_word']),float(row['legacy_range_Fx_kN_word']),float(row['source_count_word'])]
assert len(axis)==1516
cells=sorted(axis)
counts=[axis[c][2] for c in cells];total=math.fsum(counts);p=[x/total for x in counts]
rank=sorted(range(1516),key=lambda i:(-counts[i],cells[i]))
lookup={}; metrics=[];long=[];curves=[]
for j,k in enumerate(keys,1):
 rows=sorted(groups[k],key=lambda a:(int(a['source_row']),int(a['source_column'])))
 assert [(int(a['source_row']),int(a['source_column'])) for a in rows]==cells
 assert len({a['point'] for a in rows})==1
 assert [float(a['source_count']) for a in rows]==counts
 kernel=[float(a['damage_per_closed_mapped_excursion']) for a in rows]
 assert all(math.isfinite(d) and d>=0 for d in kernel)
 contrib=[a*b for a,b in zip(counts,kernel)];D=math.fsum(contrib)
 assert D>0,'Source-count-selected point has no positive normalized damage distribution'
 s=[d/D for d in contrib];lookup[k]=s
 damage_rank=sorted(range(1516),key=lambda i:(-s[i],cells[i]))
 sorted_s=[s[i] for i in damage_rank];cumul=[];a=0.
 for val in sorted_s:a+=val;cumul.append(a)
 state={'kk_r100_service':1.,'kk_r060':.6,'kk_r030':.3}[k[0]]
 row=dict(group_id=j,job=k[0],r=state,branch=k[1],population=k[2],scenario=k[3],point=rows[0]['point'],bins=1516,
  positive_damage_bins=sum(x>0 for x in contrib),total_damage=D,
  source_count_total=total,source_effective_bins=1/math.fsum(x*x for x in p),
  damage_effective_bins=1/math.fsum(x*x for x in s),
  bins_for_50_percent=next(i+1 for i,x in enumerate(cumul) if x>=.5),
  bins_for_90_percent=next(i+1 for i,x in enumerate(cumul) if x>=.9),
  top16_source_count_share=math.fsum(p[i] for i in rank[:16]),
  top16_source_damage_share=math.fsum(s[i] for i in rank[:16]),
  top16_damage_share=math.fsum(sorted_s[:16]),
  source_to_damage_TV=.5*math.fsum(abs(a-b) for a,b in zip(p,s)),
  damage_weighted_mean_Fx=math.fsum(s[i]*axis[c][0] for i,c in enumerate(cells)),
  damage_weighted_range_Fx=math.fsum(s[i]*axis[c][1] for i,c in enumerate(cells)))
 n90=row['bins_for_90_percent']
 row['source_share_of_top_damage90_bins']=math.fsum(p[i] for i in damage_rank[:n90])
 metrics.append(row)
 running=0.
 for rr,i in enumerate(rank,1):
  running+=s[i]
  curves.append(dict(group_id=j,rank=rr,source_count_cumulative=math.fsum(p[t] for t in rank[:rr]),damage_cumulative_in_source_rank=running,damage_cumulative_own_rank=cumul[rr-1]))
 for i,c in enumerate(cells):
  long.append(dict(group_id=j,source_row=c[0],source_column=c[1],mean_Fx_kN=axis[c][0],range_Fx_kN=axis[c][1],source_count=counts[i],unit_damage=kernel[i],weighted_damage=contrib[i],source_share=p[i],damage_share=s[i]))
pairs=[]
for job in ['kk_r100_service','kk_r060','kk_r030']:
 for branch in ['ascending','descending']:
  for scenario in ['EC3','F1','W3']:
   for weld in ['weld_normal','weld95']:
    a=lookup[(job,branch,'main',scenario)];b=lookup[(job,branch,'side',scenario)];w=lookup[(job,branch,weld,'D')]
    pairs.append(dict(job=job,r={'kk_r100_service':1.,'kk_r060':.6,'kk_r030':.3}[job],branch=branch,scenario=scenario,weld_definition=weld,
       main_to_weld_TV=.5*math.fsum(abs(x-y) for x,y in zip(a,w)),side_to_weld_TV=.5*math.fsum(abs(x-y) for x,y in zip(b,w)),
       main_to_side_TV=.5*math.fsum(abs(x-y) for x,y in zip(a,b)),
       main_weld_overlap=math.fsum(min(x,y) for x,y in zip(a,w)),side_weld_overlap=math.fsum(min(x,y) for x,y in zip(b,w))))
csvout('group_concentration.csv',metrics);csvout('bin_damage_allocations.csv',long);csvout('concentration_curves.csv',curves);csvout('population_allocation_overlap.csv',pairs)
put(O/'scope_and_source.json',dict(created_at=datetime.datetime.now().astimezone().isoformat(),exploratory=True,
 question='Do the most frequent registered load cells also carry fatigue damage, and do main bolts, side bolts and welds draw damage from the same cells?',
 source=dict(path=str(source),sha256=sha(source)),point_index=dict(path=str(index),sha256=sha(index)),axis_source=dict(path=str(original),sha256=sha(original)),
 actual_physical_memory=dict(total_bytes=m.total,used_bytes=m.total-m.available,used_fraction=(m.total-m.available)/m.total),
 control_selection='Each material point was selected under the original source-count accumulation. The point is held fixed for all reported cell allocations.',
 groups=48,bins_per_group=1516,population_pair_conditions=36,
 interpretation='Conditional registered memoryless closed-excursion allocations. Effective-bin counts are concentration indices, not numbers of independent samples. TV compares normalized damage allocations, not physical distance, time evolution, reliability or sampling uncertainty.',
 data_scope='The 96 registered endpoint-selected kernels exist. This analysis uses only the 48 source-count-selected kernels. It does not infer arbitrary-spectrum whole-population kernels.',
 source_count_total=total,source_effective_bins=1/math.fsum(x*x for x in p),
 minimum_damage_effective_bins=min(x['damage_effective_bins'] for x in metrics),maximum_damage_effective_bins=max(x['damage_effective_bins'] for x in metrics),
 N90_range=[min(x['bins_for_90_percent'] for x in metrics),max(x['bins_for_90_percent'] for x in metrics)],
 top16_source_damage_share_range=[min(x['top16_source_damage_share'] for x in metrics),max(x['top16_source_damage_share'] for x in metrics)],
 main_weld_overlap_range=[min(x['main_weld_overlap'] for x in pairs),max(x['main_weld_overlap'] for x in pairs)],
 source_modified=False,new_FE_jobs=0))
print(json.dumps({k:v for k,v in json.loads((O/'scope_and_source.json').read_text('utf8')).items() if k not in ['source','point_index','axis_source']},ensure_ascii=False,indent=2))
