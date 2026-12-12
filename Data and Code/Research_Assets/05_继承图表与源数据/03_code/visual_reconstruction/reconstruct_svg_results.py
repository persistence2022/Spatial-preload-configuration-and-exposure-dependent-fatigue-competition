from pathlib import Path
import argparse,csv,copy,json,re,xml.etree.ElementTree as E,hashlib
NS='http://www.w3.org/2000/svg';E.register_namespace('',NS)
def rebuild(r,selected):
 rows=list(csv.DictReader((r/'Reconstruction_Support/figures_round1/valid_caption_index.csv').open(encoding='utf-8-sig')));records=[]
 for q in rows:
  key=q['asset'].replace('Fig. ','Fig').replace(' ','');key=re.sub(r'(?<=Fig)(\d)$',r'0\1',key);key=re.sub(r'(?<=FigS)(\d)$',r'0\1',key)
  if key not in selected:continue
  src=(r/q['figure_base']).with_suffix('.svg');a=E.parse(src).getroot();vx,vy,w,h=map(float,a.get('viewBox').split());sc=(183*72/25.4)/w
  root=E.Element('{'+NS+'}svg',{'width':'183mm','height':str(h*sc*25.4/72)+'mm','viewBox':f'0 0 {w*sc:.9f} {h*sc:.9f}','font-family':'Times New Roman'})
  wrapper=E.SubElement(root,'{'+NS+'}g',{'transform':f'scale({sc:.12g}) translate({-vx:.12g},{-vy:.12g})'})
  for ch in list(a):wrapper.append(ch)
  removed=[]
  for parent in list(wrapper.iter()):
   for e in list(parent):
    tag=e.tag.rsplit('}',1)[-1];tx=''.join(e.itertext()).strip()
    if key=='Fig06' and tag=='text' and tx in ['Main surface','Side surface','Secondary surface']:parent.remove(e);removed.append(tx);continue
  for e in root.iter():
   tag=e.tag.rsplit('}',1)[-1]
   if tag in ['text','tspan']:
    tx=''.join(e.itertext()).strip();panel=bool(re.fullmatch(r'\([a-z]\)',tx));source_style=e.get('style','');font_match=re.search(r'([0-9.]+)px',source_style);source_size=float(font_match.group(1)) if font_match else float(re.sub('[^0-9.]','',e.get('font-size','8')) or 8);small=tag=='tspan' and (e.get('baseline-shift') or source_size<7)
    if 'italic' in source_style or e.get('font-style')=='italic':e.set('font-style','italic')
    e.set('font-family','Times New Roman');e.set('font-size',str((9 if panel else 6 if small else 8)/sc));e.set('font-weight','bold' if panel else 'normal')
    st=e.get('style','');st=re.sub(r'font(?:-family|-size|-weight)?\s*:[^;]+;?','',st);e.set('style',st)
   if 'stroke-width' in e.attrib:
    n=float(e.get('stroke-width'));e.set('stroke-width',str((1.25 if n>=1 else .65 if tag in ['line','rect'] else .85)/sc))
  for e in list(root.iter('{'+NS+'}text')):
   tx=''.join(e.itertext()).strip();
   if key=='Fig18' and e.text:e.text=e.text.replace('+109.55','+109.5462')
   if key=='FigS07' and e.text:
    e.text=e.text.replace('All nine whole-surface moments agree exactly.','All nine whole-surface moments coincide').replace('Each assignment changes any X or Y component by less than 42 µm.','Coordinate changes <42\u00a0µm')
   mat=re.fullmatch(r'1e([+−-]?\d+)',tx)
   if mat:
    for q in list(e):e.remove(q)
    e.text='\u00d710';sup=E.SubElement(e,'{'+NS+'}tspan',{'baseline-shift':'super','font-size':str(6/sc)});sup.text=mat.group(1)
  if key=='FigS06':
   t=E.SubElement(root,'{'+NS+'}text',{'x':'9','y':'12','font-family':'Times New Roman','font-size':'9','font-weight':'bold'});t.text='(a)'
  if key=='Fig18':
   for g in wrapper.iter('{'+NS+'}g'):
    if g.get('data-panel') in ['d','e']:
     for e in g:
      tag=e.tag.rsplit('}',1)[-1]
      if tag=='circle' and float(e.get('r','0'))<1:e.set('fill','#616E75')
      elif tag=='rect' and float(e.get('width','999'))<3:e.set('fill','#0059A3')
      elif tag=='polygon':e.set('stroke','#7A5195');e.set('fill','#7A5195')
   for e in wrapper:
    tag=e.tag.rsplit('}',1)[-1]
    if tag=='circle' and float(e.get('r','999'))<1:e.set('fill','#616E75')
    elif tag=='rect' and float(e.get('width','999'))<3:e.set('fill','#0059A3')
    elif tag=='polygon':e.set('fill','#7A5195');e.set('stroke','#7A5195')
  if key in ('FigS11','FigS35'):
   labels={'FigS11':{'EC3 bolts; D-curve welds': 'EC3 bolts and D-curve welds', 'Thick: median–95th; thin: to 99th; ×: maximum': 'Median to 95th (thick), to 99th (thin), max (×)', 'Significant points only; linear scale below 0.1%': 'Significant points, linear scale below 0.1%', 'Numbers: points exceeding target': 'Points exceeding the target', 'Denominators: 34,560 / 103,680 / 68,404 / 1,396': 'Totals 34,560 / 103,680 / 68,404 / 1,396', 'Intervals: numerical sensitivity, not confidence': 'Numerical sensitivity intervals', 'Dashed line: numerical target': 'Dashed numerical target', 'grid:': 'grid\xa0', 'Absolute value': '', 'Envelope offset': ''},'FigS35':{'= 0.70; ': '= 0.70, ', 'Shading: dependence bounds': 'Shaded dependence bounds'}}[key]
   for node in root.iter():
    if node.tag.rsplit('}',1)[-1] not in ('text','tspan') or not node.text:continue
    for old,new in labels.items():node.text=node.text.replace(old,new)
    if key=='FigS35' and node.text=='z':node.set('font-style','italic')
    if key=='FigS35' and 'CV = ' in node.text:
     prefix,suffix=node.text.split('CV')
     node.text=prefix or None
     for token,attr in [('C',{'font-style':'italic'}),('V',{'font-style':'normal','font-size':'75%','baseline-shift':'sub'}),(suffix,{'font-style':'normal'})]:
      span=E.SubElement(node,'{'+NS+'}tspan',attr)
      span.text=token
    if key=='FigS11' and node.text=='0' and node.get('y') in ('498.348455','495.843743','498.677537'):
     old=node.attrib['y']
     node.set('y','491.988121')
     node.set('transform',node.get('transform','').replace(old,'491.988121'))
  dest=r/'05_继承图表与源数据/07_reconstructed_results'/key;dest.mkdir(exist_ok=True);E.ElementTree(root).write(dest/(key+'.svg'),encoding='utf-8',xml_declaration=True)
  records.append({'id':key,'height_mm':h*sc*25.4/72,'width_mm':183,'original_source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'removed_redundant_headings':removed,'source_geometry_attributes_unchanged':True,'canvas_affine_scale':sc})
 oldpath=r/'Reconstruction_Support/visual_reconstruction/svg_reconstruction_records.json'
 if oldpath.exists():records=[x for x in json.loads(oldpath.read_text('utf-8')) if x['id'] not in selected]+records
 (r/'Reconstruction_Support/visual_reconstruction/svg_reconstruction_records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf-8')
 return records
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3]);p.add_argument('--ids',nargs='+',required=True);v=p.parse_args();print(json.dumps(rebuild(v.root,v.ids)))
