import os
from pathlib import Path
import sys,json,zipfile,copy,re
from xml.dom import minidom
from lxml import etree
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(R/'04_方法与机制图/math_deps'))
from latex2mathml.converter import convert
MN='http://schemas.openxmlformats.org/officeDocument/2006/math';AN='http://schemas.openxmlformats.org/drawingml/2006/main'
xslt=etree.XSLT(etree.parse(os.environ.get('MML2OMML_XSL') or str(Path(os.environ.get('PROGRAMFILES','C:/Program Files'))/'Microsoft Office/root/Office16/MML2OMML.XSL')))
P=R/'04_方法与机制图'
for fig in json.loads((P/'publication_layouts.json').read_text('utf8')):
 if len(sys.argv)>1 and fig['id']!=sys.argv[1]:continue
 f=P/(fig['id']+'.pptx');z=zipfile.ZipFile(f);parts={n:z.read(n) for n in z.namelist()};z.close();dom=minidom.parseString(parts['ppt/slides/slide1.xml']);changed=[]
 for spec in fig['objects']:
  if spec['kind']!='math':continue
  math=xslt(etree.fromstring(convert(spec['tex']).encode())).getroot()
  for run in math.iter('{'+MN+'}r'):
   for wrong in list(run):
    if wrong.tag.startswith('{http://schemas.openxmlformats.org/wordprocessingml/'):run.remove(wrong)
   pr=etree.Element('{'+AN+'}rPr');pr.set('sz',str(int(spec['size']*100)));pr.set('lang','en-US')
   fill=etree.SubElement(pr,'{'+AN+'}solidFill');cl=etree.SubElement(fill,'{'+AN+'}srgbClr');cl.set('val',spec['color']);ft=etree.SubElement(pr,'{'+AN+'}latin');ft.set('typeface','Cambria Math')
   j=1 if len(run) and run[0].tag=='{'+MN+'}rPr' else 0;run.insert(j,pr)
                                                                                  
  for run in math.iter('{'+MN+'}r'):
   value=''.join(run.find('{'+MN+'}t').itertext()) if run.find('{'+MN+'}t') is not None else ''
   standard=bool(re.match(r'^(?:max|min|ln|log|sin|cos|arg|Pr)',value))
   descs=re.findall(r'\\mathrm\{([^}]+)\}',spec['tex'])
   descriptive=value in descs and any(a.tag=='{'+MN+'}sub' for a in run.iterancestors())
   if standard or descriptive:
    rp=run.find('{'+MN+'}rPr')
    if rp is None:rp=etree.Element('{'+MN+'}rPr');run.insert(0,rp)
    sty=rp.find('{'+MN+'}sty')
    if sty is None:sty=etree.SubElement(rp,'{'+MN+'}sty')
    sty.set('{'+MN+'}val','p')
    ap=run.find('{'+AN+'}rPr')
    if ap is not None:ap.set('i','0')
                                                                           
                                                                         
  for sub in math.iter('{'+MN+'}sub'):
   for run in list(sub):
    if run.tag!='{'+MN+'}r':continue
    text=run.find('{'+MN+'}t')
    if text is None or not text.text:continue
    labels=[d for d in descs if text.text.startswith(d+',')]
    if not labels:continue
    label=max(labels,key=len);tail=text.text[len(label)+1:]
    if not tail:continue
    pos=list(sub).index(run);sub.remove(run)
    for offset,(value,style) in enumerate(((label+',','p'),(tail,'i'))):
     segment=copy.deepcopy(run);segment.find('{'+MN+'}t').text=value
     rp=segment.find('{'+MN+'}rPr')
     if rp is None:rp=etree.Element('{'+MN+'}rPr');segment.insert(0,rp)
     sty=rp.find('{'+MN+'}sty')
     if sty is None:sty=etree.SubElement(rp,'{'+MN+'}sty')
     sty.set('{'+MN+'}val',style)
     ap=segment.find('{'+AN+'}rPr')
     if ap is not None:ap.set('i','0' if style=='p' else '1')
     sub.insert(pos+offset,segment)
  om=etree.tostring(math,encoding='unicode')
  for shape in dom.getElementsByTagName('p:sp'):
   names=shape.getElementsByTagName('p:cNvPr')
   if not names or names[0].getAttribute('name')!=spec['name']:continue
   pars=shape.getElementsByTagName('a:p');para=pars[0]
   for ch in list(para.childNodes):
    if ch.nodeType==ch.ELEMENT_NODE and ch.tagName not in ['a:pPr','a:endParaRPr']:para.removeChild(ch)
   wrapper=minidom.parseString('<a14:m xmlns:a14="http://schemas.microsoft.com/office/drawing/2010/main">'+om+'</a14:m>').documentElement
   para.insertBefore(dom.importNode(wrapper,True),para.getElementsByTagName('a:endParaRPr')[0] if para.getElementsByTagName('a:endParaRPr') else None)
   changed.append(spec['name']);break
 assert len(changed)==sum(x['kind']=='math' for x in fig['objects'])
 parts['ppt/slides/slide1.xml']=dom.toxml(encoding='UTF-8')
 tmp=f.with_suffix('.math.tmp')
 with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as out:
  for name,content in parts.items():out.writestr(name,content)
 tmp.replace(f)
 (R/'Reconstruction_Support/visual_reconstruction'/('native_math_'+fig['id']+'.json')).write_text(json.dumps(dict(figure=fig['id'],equations=changed,source='Microsoft Office MML2OMML XSL and DrawingML a14:m'),indent=2),'utf8')
 print(fig['id'],len(changed),'native Office equations inserted')
