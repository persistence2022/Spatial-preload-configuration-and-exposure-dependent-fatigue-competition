from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from openpyxl import Workbook
import copy, csv, io, json, hashlib, shutil

SRC=Path(__file__).resolve().parent
OUT=SRC.parent
for name in ['spatial_comparison.csv','preload_positions.csv','exposure_segments.csv','exposure_summary.csv','population_controls.csv','source_native.pptx']:
 if not (SRC/name).is_file():raise FileNotFoundError(SRC/name)
rows=list(csv.DictReader((SRC/'spatial_comparison.csv').open(encoding='utf-8-sig')))
segments=list(csv.DictReader((SRC/'exposure_segments.csv').open(encoding='utf-8-sig')))
sel=[r for r in segments if float(r['retention'])==.3 and r['branch']=='descending' and r['population']=='main' and r['scenario']=='W3']
assert len(sel)==2
a,b=[float(r['normalized_equal']) for r in sel],[float(r['normalized_source']) for r in sel]
xstar=float(sel[0]['lambda_end'])
xs=[.9999,xstar,1.0]
ys=[[((1-x)*a[i]+x*b[i])*1e12 for x in xs] for i in range(2)]
envelope=[max(u,v) for u,v in zip(*ys)]
shortcut=[((1-x)*max(a)+x*max(b))*1e12 for x in xs]
effect=100*(shortcut[1]/envelope[1]-1)
assert abs(effect-49.73999267736)<1e-7
with (SRC/'exposure_plot.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['exposure_mix','point_A_damage_x1e12','point_B_damage_x1e12','fixed_point_envelope_x1e12','endpoint_shortcut_x1e12'])
 w.writerows(zip(xs,*ys,envelope,shortcut))
cfg={'canvas_points':[1440,900],'exposure_xstar':xstar,'relative_overestimate_percent':effect,'spatial_pairs':len(rows),'boltward_pairs':sum(float(r['delta_C'])>0 for r in rows),'lower_damage_pairs':sum(float(r['Gnode'])<1 for r in rows),'exposure_condition':{'retention':.3,'branch':'descending','resistance':'W3','population':'main'},'a':a,'b':b}
(SRC/'plot_config.json').write_text(json.dumps(cfg,indent=2),'utf-8')

NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
R='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
def tag(n):
 p,l=n.split(':');return '{'+NS[p]+'}'+l
def elem(n,**attrs):return E.Element(tag(n),**{k:str(v) for k,v in attrs.items()})
def dump(r):return E.tostring(r,encoding='utf-8',xml_declaration=True,standalone=True)
def workbook(series):
 wb=Workbook();ws=wb.active;ws.title='Data'
 precise={}
 for i,(name,x,y) in enumerate(series):
  col=i*2+1;ws.cell(1,col,name+' x');ws.cell(1,col+1,name+' y')
  for j,(xx,yy) in enumerate(zip(x,y),2):
   for c,v in [(col,xx),(col+1,yy)]:
    cl=ws.cell(j,c,float(v));precise[cl.coordinate]=repr(float(v))
 ws.cell(8,1,'Data from the final manuscript. See accompanying CSV files and slide notes.')
 for row in ws:
  for cell in row:
   from openpyxl.styles import Font
   cell.font=Font(name='Times New Roman',size=11)
 buf=io.BytesIO();wb.save(buf);out=io.BytesIO()
 with ZipFile(io.BytesIO(buf.getvalue())) as z,ZipFile(out,'w',ZIP_DEFLATED) as w:
  for info in z.infolist():
   data=z.read(info.filename)
   if info.filename=='xl/worksheets/sheet1.xml':
    root=E.fromstring(data)
    for cl in root.findall('.//{*}c'):
     if cl.get('r') in precise:cl.find('{*}v').text=precise[cl.get('r')]
    data=dump(root)
   w.writestr(info,data)
 return out.getvalue()
def chart(base,series):
 r=copy.deepcopy(base);sc=r.find('.//c:scatterChart',NS)
 for n in list(sc):
  if E.QName(n).localname=='ser':sc.remove(n)
 sc.find('c:scatterStyle',NS).set('val','lineMarker')
 insert=2
 for i,(name,x,y) in enumerate(series):
  ser=elem('c:ser');ser.append(elem('c:idx',val=i));ser.append(elem('c:order',val=i))
  tx=elem('c:tx');vv=elem('c:v');vv.text=name;tx.append(vv);ser.append(tx)
  marker=elem('c:marker');marker.append(elem('c:symbol',val='none'));ser.append(marker)
  for axis,vals,col in [('xVal',x,i*2+1),('yVal',y,i*2+2)]:
   from openpyxl.utils import get_column_letter
   va=elem('c:'+axis);ref=elem('c:numRef');formula=elem('c:f');letter=get_column_letter(col)
   formula.text=f"Data!${letter}$2:${letter}${len(vals)+1}";ref.append(formula)
   cache=elem('c:numCache');fc=elem('c:formatCode');fc.text='General';cache.append(fc);cache.append(elem('c:ptCount',val=len(vals)))
   for k,v in enumerate(vals):
    pt=elem('c:pt',idx=k);val=elem('c:v');val.text=repr(float(v));pt.append(val);cache.append(pt)
   ref.append(cache);va.append(ref);ser.append(va)
  ser.append(elem('c:smooth',val=0));sc.insert(insert,ser);insert+=1
                                                                
 for el in r.findall('.//c:legendEntry',NS):el.getparent().remove(el)
 return dump(r)

spatial=[]
for name in ['EC3','F1','W3']:
 rr=[r for r in rows if r['resistance']==name]
 spatial.append((name,[float(r['delta_C']) for r in rr],[100*(float(r['Gnode'])-1) for r in rr]))
spatial.append(('Unchanged damage',[.6,.95],[0,0]))
exposure=[('Point A',xs,ys[0]),('Point B',xs,ys[1]),('Fixed-point envelope',xs,envelope),('Endpoint shortcut',xs,shortcut)]
with ZipFile(SRC/'source_native.pptx') as z:
 parts={info.filename:z.read(info.filename) for info in z.infolist()}
r=E.fromstring(parts['ppt/slides/slide1.xml']);tree=r.find('.//p:spTree',NS)
keep={'tower_geometry','joint_geometry','competition_equation','spatial_comparison_chart'}
for node in list(tree):
 if E.QName(node).localname in ['nvGrpSpPr','grpSpPr']:continue
 name=node.find('.//p:cNvPr',NS)
 if name is None or name.get('name') not in keep:tree.remove(node)
native_chart=next(n for n in tree if E.QName(n).localname=='graphicFrame')
mathshape=copy.deepcopy(next(n for n in tree if n.find('.//p:cNvPr',NS) is not None and n.find('.//p:cNvPr',NS).get('name')=='competition_equation'))
                                                          
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
for n in mathshape.findall('.//p:cNvPr',NS):n.set('id','9010');n.set('name','damage_scale_equation')
for om in mathshape.findall('.//{'+M+'}oMath'):
 for n in list(om):om.remove(n)
 def mr(text):
  rr=E.Element('{'+M+'}r');pr=E.SubElement(rr,'{'+M+'}rPr');E.SubElement(pr,'{'+M+'}sty',{'{'+M+'}val':'p'})
  ar=E.SubElement(rr,tag('a:rPr'),sz='2500',lang='en-US');E.SubElement(ar,tag('a:latin'),typeface='Cambria Math')
  E.SubElement(rr,'{'+M+'}t').text=text;return rr
 om.append(mr('×'))
 sup=E.SubElement(om,'{'+M+'}sSup');base=E.SubElement(sup,'{'+M+'}e');base.append(mr('10'));ex=E.SubElement(sup,'{'+M+'}sup');ex.append(mr('−12'))
tree.append(mathshape)
new=copy.deepcopy(native_chart);nv=new.find('.//p:cNvPr',NS);nv.set('name','exposure_chart');nv.set('id','9000')
new.find('.//c:chart',NS).set(tag('r:id'),'rIdExposure');tree.append(new)
parts['ppt/slides/slide1.xml']=dump(r)
rels=E.fromstring(parts['ppt/slides/_rels/slide1.xml.rels'])
E.SubElement(rels,'{'+R+'}Relationship',Id='rIdExposure',Type=NS['r']+'/chart',Target='../charts/chart2.xml')
parts['ppt/slides/_rels/slide1.xml.rels']=dump(rels)
chartbase=E.fromstring(parts['ppt/charts/chart1.xml'])
parts['ppt/charts/chart1.xml']=chart(chartbase,spatial)
parts['ppt/charts/chart2.xml']=chart(chartbase,exposure)
for i,data in [(1,spatial),(2,exposure)]:
 rel=E.Element('{'+R+'}Relationships',nsmap={None:R})
 E.SubElement(rel,'{'+R+'}Relationship',Id='rId1',Type=NS['r']+'/package',Target=f'../embeddings/ChartData{i}.xlsx')
 parts[f'ppt/charts/_rels/chart{i}.xml.rels']=dump(rel)
 parts[f'ppt/embeddings/ChartData{i}.xlsx']=workbook(data)
types=E.fromstring(parts['[Content_Types].xml'])
E.SubElement(types,'{'+CT+'}Override',PartName='/ppt/charts/chart2.xml',ContentType='application/vnd.openxmlformats-officedocument.drawingml.chart+xml')
parts['[Content_Types].xml']=dump(types)
with ZipFile(SRC/'native_seed.pptx','w',ZIP_DEFLATED) as z:
 for name,data in parts.items():z.writestr(name,data)
print(json.dumps({'seed':str(SRC/'native_seed.pptx'),'config':cfg},ensure_ascii=False))
