from pathlib import Path
import csv, json, hashlib, collections, struct, ctypes, datetime, math, gzip, argparse

HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description='Recompute selected spatial-cycle comparisons from losslessly packaged original records. No finite-element solve is invoked.')
parser.add_argument('--output-dir',type=Path,default=HERE)
args=parser.parse_args()
OUT=args.output_dir.resolve(); OUT.mkdir(exist_ok=True,parents=True)
RAW=HERE/'raw_sources'
assert RAW.is_dir(), 'Place raw_sources beside this script.'
def raw_open(p,mode='rb',**kwargs):
    return gzip.open(p,mode,**kwargs) if p.suffix=='.gz' else p.open(mode,**kwargs)
def raw_identity(p):
    h=hashlib.sha256(); n=0
    with raw_open(p) as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b);n+=len(b)
    return h.hexdigest(),n
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
class MEM(ctypes.Structure):
    _fields_=[('dwLength',ctypes.c_ulong),('dwMemoryLoad',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in ['ullTotalPhys','ullAvailPhys','ullTotalPageFile','ullAvailPageFile','ullTotalVirtual','ullAvailVirtual','ullAvailExtendedVirtual']]
m=MEM();m.dwLength=ctypes.sizeof(m)
assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
mem={'used_bytes':m.ullTotalPhys-m.ullAvailPhys,'total_bytes':m.ullTotalPhys,'used_fraction':(m.ullTotalPhys-m.ullAvailPhys)/m.ullTotalPhys}
assert mem['used_fraction']<=.85
def writecsv(name,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def fhex(x):return struct.pack('>d',float(x)).hex()
def statekey(s):
    return (s['step'],s['frame'],s['native_increment'],fhex(s['step_time']),s['branch_id'],s['leg_id'],fhex(s['load_coordinate']))
def cyclekey(q):return(q['values_hex'][0],statekey(q['start_state']),statekey(q['end_state']))
fields=['uniquely_paired_00','uniquely_paired_0plus','uniquely_paired_plus0','uniquely_paired_plusplus','unpaired_active0','unpaired_active1','ambiguous_shared_endpoint_keys']
suffix={'00':'00','0+':'0plus','+0':'plus0','++':'plusplus'}
sources=[];summary=[];pointout=[];pairout=[];statesout=[];unpairedout=[];seenstates=set();mismatches=[]
def walk_file_records(x):
    if isinstance(x,dict):
        if 'path' in x and 'sha256' in x:yield x
        for v in x.values():yield from walk_file_records(v)
    elif isinstance(x,list):
        for v in x:yield from walk_file_records(v)
for label,expectedhash in [('spatial000','e789680e15b759da4be43c75e8999e66800cdb392bad149dc87a1da4cbac02af'),('spatial180','560802174e55b83d8bd8c50723cb4cc884386cd486762f29a02d5d802620aa17')]:
    td=RAW/label
    tf=td/(label+'_mandatory_EC3_cycle_topology.csv');assert sha(tf)==expectedhash
    rows=list(csv.DictReader(tf.open(encoding='utf-8-sig')));byid={int(r['point_id']):r for r in rows}
    sources.append({'path':str(tf),'bytes':tf.stat().st_size,'sha256':expectedhash,'role':'selected-point cycle topology'})
    contract=RAW/'cycle_source_contract.json'
    original_records=json.loads(contract.read_text(encoding='utf-8-sig'))[label]
    sources.append({'path':str(contract),'bytes':contract.stat().st_size,'sha256':sha(contract),'role':'exact uncompressed cycle data identities'})
    runs=[]
    for case in ['uniform',label]:
        f=RAW/label/(case+'_selected_cycles.jsonl.gz')
        h0,original_bytes=raw_identity(f)
        recorded=[v for v in original_records if v['path'].replace('\\','/').split('/')[-1]==f.name.removesuffix('.gz')]
        assert len(recorded)==1 and h0==recorded[0]['sha256'] and original_bytes==recorded[0]['bytes']
        sources.append({'path':str(f),'bytes':original_bytes,'sha256':h0,'matches_original_manifest_sha256':True,'original_path_record_preserved':recorded[0]['path'],'role':'saved MATLAB cycle endpoint and binary64 words'})
        d=collections.defaultdict(list)
        with raw_open(f,'rt',encoding='utf-8-sig') as stream:
            for line_no,line in enumerate(stream,1):
                q=json.loads(line)
                if q['scenario']!='EC3' or q['point_id'] not in byid:continue
                assert q['family']==byid[q['point_id']]['family']
                assert not q['goodman_applied'] and q['mean_model']=='none'
                for v,h in zip(q['values'],q['values_hex']):
                    if v is None:
                        assert not math.isfinite(struct.unpack('>d',bytes.fromhex(h))[0])
                    else:
                        assert fhex(v)==h
                q['_line']=line_no;d[q['point_id']].append(q)
        assert raw_identity(f)==(h0,original_bytes)
        runs.append(d)
    catcount=collections.Counter();paircount=collections.Counter();topcount=collections.Counter()
    for pid,r in byid.items():
        a,b=runs[0][pid],runs[1][pid]
        aa=collections.defaultdict(list);bb=collections.defaultdict(list)
        for q in a:aa[cyclekey(q)].append(q)
        for q in b:bb[cyclekey(q)].append(q)
        same=collections.Counter(cyclekey(q) for q in a)==collections.Counter(cyclekey(q) for q in b)
        counts={x:0 for x in fields};counts['same_endpoint_topology']=same
        counts['cycle_rows0']=len(a);counts['cycle_rows1']=len(b)
        for k in sorted(set(aa)|set(bb)):
            x=aa.get(k,[]);y=bb.get(k,[])
            if len(x)==len(y)==1:
                u,v=x[0],y[0];cat=('+' if u['active'] else '0')+('+' if v['active'] else '0')
                counts['uniquely_paired_'+suffix[cat]]+=1;paircount[(r['family'],cat)]+=1
                sid=[]
                for which,q in [('baseline',u),('spatial',v)]:
                    for pos in ['start_state','end_state']:
                        st=q[pos];key=(label,which,st['state_id'])
                        if key not in seenstates:
                            seenstates.add(key);statesout.append({'comparison':label,'case_role':which,**st,'step_time_hex':fhex(st['step_time']),'load_coordinate_hex':fhex(st['load_coordinate'])})
                mk=json.loads(r['material_key'])
                pairout.append({'comparison':label,'point_id':pid,'family':r['family'],'material_key':r['material_key'],'bolt_id':mk[0],'element':mk[2],'integration_point':mk[3],'material_angle_deg':mk[4],'damage_category':r['damage_category'],'cycle_activity':cat,'count_hex':u['values_hex'][0],'Count':u['values'][0],'baseline_source_job':u['source_job'],'spatial_source_job':v['source_job'],'baseline_start_state_id':u['start_state']['state_id'],'baseline_end_state_id':u['end_state']['state_id'],'spatial_start_state_id':v['start_state']['state_id'],'spatial_end_state_id':v['end_state']['state_id'],'baseline_cycle_index':u['cycle_index'],'spatial_cycle_index':v['cycle_index'],'baseline_jsonl_line':u['_line'],'spatial_jsonl_line':v['_line'],'baseline_effective_range_MPa':u['values'][6],'spatial_effective_range_MPa':v['values'][6],'baseline_effective_range_hex':u['values_hex'][6],'spatial_effective_range_hex':v['values_hex'][6],'baseline_cutoff_MPa':u['values'][7],'spatial_cutoff_MPa':v['values'][7],'baseline_cutoff_hex':u['values_hex'][7],'spatial_cutoff_hex':v['values_hex'][7],'baseline_signed_margin_MPa':u['values'][8],'spatial_signed_margin_MPa':v['values'][8],'baseline_signed_margin_hex':u['values_hex'][8],'spatial_signed_margin_hex':v['values_hex'][8],'baseline_cycle_damage':u['values'][19],'spatial_cycle_damage':v['values'][19],'baseline_cycle_damage_hex':u['values_hex'][19],'spatial_cycle_damage_hex':v['values_hex'][19]})
            else:
                if x and y:counts['ambiguous_shared_endpoint_keys']+=1
                counts['unpaired_active0']+=sum(q['active'] for q in x)
                counts['unpaired_active1']+=sum(q['active'] for q in y)
                for role,qq in [('baseline',x),('spatial',y)]:
                    for q in qq:
                        unpairedout.append({'comparison':label,'point_id':pid,'material_key':r['material_key'],'family':r['family'],'role':role,'active':q['active'],'reason':'ambiguous_shared_endpoint' if x and y else 'endpoint_key_absent_other_case','source_job':q['source_job'],'original_jsonl_line':q['_line'],'cycle_index':q['cycle_index'],'original_cycle_object':json.dumps({k:v for k,v in q.items() if k!='_line'},ensure_ascii=False,separators=(',',':'))})
        for key,actual in counts.items():
            expected=(r[key]=='True') if key=='same_endpoint_topology' else int(r[key])
            if actual!=expected:mismatches.append({'comparison':label,'point':pid,'key':key,'actual':actual,'expected':expected})
        catcount[(r['family'],r['damage_category'])]+=1;topcount[same]+=1
        mk=json.loads(r['material_key'])
        pointout.append({'comparison':label,**r,'bolt_id':mk[0],'element':mk[2],'integration_point':mk[3],'material_angle_deg':mk[4]})
    summary.append({'comparison':label,'selected_points':len(rows),'same_endpoint_topology':topcount[True],'different_endpoint_topology':topcount[False],'selected_point_activity':[{'family':k[0],'category':k[1],'count':v} for k,v in sorted(catcount.items())],'uniquely_paired_cycle_activity':[{'family':k[0],'category':k[1],'count':v} for k,v in sorted(paircount.items())]})
writecsv('selected_material_point_activation.csv',pointout)
writecsv('uniquely_paired_cycle_activation.csv',pairout)
writecsv('cycle_native_endpoint_states.csv',statesout)
stats=[]
for s in summary:
    for q in s['selected_point_activity']:stats.append({'comparison':s['comparison'],'unit':'selected_material_point',**q})
    for q in s['uniquely_paired_cycle_activity']:stats.append({'comparison':s['comparison'],'unit':'uniquely_endpoint_paired_cycle',**q})
writecsv('activation_summary_counts.csv',stats)
if unpairedout:writecsv('unpaired_or_ambiguous_cycles_retained.csv',unpairedout)
out={'created':datetime.datetime.now().astimezone().isoformat(),'passed':not mismatches,'runtime_memory_gate':mem,'summary':summary,'point_rows':len(pointout),'unique_paired_cycle_rows':len(pairout),'endpoint_state_rows':len(statesout),'mismatches':mismatches,'sources':sources,'pairing':'Per same selected material point. Count binary64 word and ordered start/end step, frame, native increment, binary64 step time, branch, leg and binary64 load coordinate. Source jobs remain distinct. No tolerance or arbitrary ambiguous match.','scope':'Mandatory zero-to-positive or positive-to-zero EC3 material points selected in archived uniform-to-spatial comparisons. Not entire material domain. Not chronology or contact causality.','no_new_FE':True,'mean_model':'none','Goodman_applied':False,'reference_accepted':False,'outputs':[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.glob('*.csv'))]}
out['unpaired_or_ambiguous_cycles_retained']=len(unpairedout)
out['unpaired_or_ambiguous_active_cycles']=sum(x['active'] for x in unpairedout)
out['ambiguous_cycles']=sum(x['reason']=='ambiguous_shared_endpoint' for x in unpairedout)
out['all_selected_points_have_uniquely_paired_switch']=all(int(x['uniquely_paired_0plus'])+int(x['uniquely_paired_plus0'])>0 for x in pointout)
(OUT/'cycle_activation_extraction_verified.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:out[k] for k in ['passed','runtime_memory_gate','point_rows','unique_paired_cycle_rows','endpoint_state_rows','mismatches','summary']},ensure_ascii=False))
assert not mismatches
