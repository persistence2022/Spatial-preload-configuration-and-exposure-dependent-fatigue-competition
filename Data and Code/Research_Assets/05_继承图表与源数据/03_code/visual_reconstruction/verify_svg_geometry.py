from pathlib import Path
import xml.etree.ElementTree as E,csv,json,re,collections,hashlib,argparse

def run(r):
 a=r/'Reconstruction_Support/visual_reconstruction';rows=list(csv.DictReader((r/'Reconstruction_Support/figures_round1/valid_caption_index.csv').open(encoding='utf-8-sig')));records=json.loads((a/'svg_reconstruction_records.json').read_text('utf-8'));lookup={}
 for x in rows:
  k=x['asset'].replace('Fig. ','Fig').replace(' ','');k=re.sub(r'(?<=Fig)(\d)$',r'0\1',k);k=re.sub(r'(?<=FigS)(\d)$',r'0\1',k);lookup[k]=x
 keys=('x','y','x1','x2','y1','y2','cx','cy','r','rx','ry','width','height','d','points');tags=('path','line','polyline','polygon','rect','circle','ellipse')
 def signature(p):
  return collections.Counter((e.tag.rsplit('}',1)[-1],tuple((k,e.get(k)) for k in keys if k in e.attrib)) for e in E.parse(p).getroot().iter() if e.tag.rsplit('}',1)[-1] in tags)
 res=[]
 for q in records:
  src=(r/lookup[q['id']]['figure_base']).with_suffix('.svg');dst=r/'05_继承图表与源数据/07_reconstructed_results'/q['id']/(q['id']+'.svg');x,y=signature(src),signature(dst);assert x==y,q['id'];res.append({'id':q['id'],'geometry_objects':sum(x.values()),'all_source_geometry_attributes_exact':True,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'display_transform':'One recorded uniform affine canvas scale. No data geometry changes.'})
 (a/'svg_original_geometry_independent_verified.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),'utf-8');print(len(res),sum(x['geometry_objects'] for x in res))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3]);v=p.parse_args();run(v.root)
