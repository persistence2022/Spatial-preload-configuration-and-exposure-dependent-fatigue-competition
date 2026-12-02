from pathlib import Path
import xml.etree.ElementTree as E,copy,re,json,argparse,hashlib
NS='http://www.w3.org/2000/svg';E.register_namespace('',NS)
SPECS={'Contact_moment_routes_and_origin_invariance':('S10',['FigS08','FigS15'],[6,2]),'Finite_rotation_and_arc_length_response':('S13',['FigS18','FigS22'],[3,3])}
def build(r):
 o=r/'05_继承图表与源数据/07_reconstructed_results';records=[]
 for name,(gid,ids,counts) in SPECS.items():
  root=E.Element('{'+NS+'}svg',{'width':'183mm','font-family':'Times New Roman'});W=183*72/25.4;y=0;labelidx=0;sources=[]
  for part,(key,count) in enumerate(zip(ids,counts)):
   src=o/key/(key+'.svg');a=E.parse(src).getroot();v=[float(q) for q in a.get('viewBox',f"0 0 {a.get('width')} {a.get('height')}").replace(',',' ').split()];sc=W/v[2];H=v[3]*sc;idsmap={e.get('id'):f'p{part}_{e.get("id")}' for e in a.iter() if e.get('id')}
   for e in a.iter():
    for k,val in list(e.attrib.items()):
     if k=='id':e.set(k,idsmap[val]);continue
     for old,new in idsmap.items():val=val.replace('url(#'+old+')','url(#'+new+')');val=new if val==old and k.endswith('href') else '#'+new if val=='#'+old else val
     e.set(k,val)
   labels=[]
   for e in a.iter():
    if e.tag.rsplit('}',1)[-1] not in ['text','tspan']:continue
    tx=''.join(e.itertext()).strip()
    if re.fullmatch(r'\([a-z]\)',tx):
     labels.append(e)
    st=e.get('style','');
    if 'italic' in st:e.set('font-style','italic')
    st=re.sub(r'font\s*:[^;]+;?','',st);e.set('style',st);e.set('font-family','Times New Roman')
                                                                                       
   assert len(labels)==count,(key,len(labels),count)
   for e in labels:
    old=''.join(e.itertext()).strip();idx=ord(old[1])-97;assert idx<count
    for ch in list(e):e.remove(ch)
    e.text='('+chr(97+labelidx+idx)+')';e.set('style',re.sub(r'font-(?:size|weight)\s*:[^;]+;?','',e.get('style','')));e.set('font-size',str(9/sc));e.set('font-weight','bold')
   g=E.SubElement(root,'{'+NS+'}g',{'transform':f'translate(0 {y}) scale({sc}) translate({-v[0]} {-v[1]})'})
   g.set('style',a.get('style',''));
   for ch in list(a):g.append(ch)
   sources.append({'source':str(src.relative_to(r)),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'panels':count});labelidx+=count;y+=H+8
  y-=8;root.set('height',f'{y*25.4/72}mm');root.set('viewBox',f'0 0 {W} {y}');dest=o/name;dest.mkdir(exist_ok=True);E.ElementTree(root).write(dest/(name+'.svg'),encoding='utf-8',xml_declaration=True)
  records.append({'id':name,'group_id':gid,'height_mm':y*25.4/72,'width_mm':183,'panels':labelidx,'sources':sources,'data_geometry_unchanged':True})
 (r/'Reconstruction_Support/visual_reconstruction/stacked_vector_records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf-8');print(json.dumps(records))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3]);v=p.parse_args();build(v.root)
