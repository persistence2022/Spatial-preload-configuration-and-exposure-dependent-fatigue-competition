from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
import io,json,shutil,hashlib
SRC=Path(__file__).resolve().parent
OUT=SRC.parent
PPT=OUT/'graphical_abstract_final.pptx'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
P='http://schemas.openxmlformats.org/presentationml/2006/main'
NS={'a':A,'p':P}
raw=PPT.read_bytes()
with ZipFile(io.BytesIO(raw)) as z:parts={n:z.read(n) for n in z.namelist()}
r=E.fromstring(parts['ppt/slides/slide1.xml'])
fixed=[]
for run in r.findall('.//a:r',NS):
 text=run.find('a:t',NS)
 if text is None or '°' not in (text.text or ''):continue
 pr=run.find('a:rPr',NS);pr.set('lang','en-US');pr.set('altLang','en-US')
 ea=pr.find('a:ea',NS)
 if ea is None:
  ea=E.Element('{'+A+'}ea',typeface='Times New Roman')
  latin=pr.find('a:latin',NS);pr.insert(list(pr).index(latin)+1,ea)
 else:ea.set('typeface','Times New Roman')
 fixed.append(text.text)
assert len(fixed)==2
parts['ppt/slides/slide1.xml']=E.tostring(r,encoding='utf-8',xml_declaration=True,standalone=True)
for name in ['docProps/core.xml','docProps/app.xml']:
 r=E.fromstring(parts[name])
 remove={'revision','lastModifiedBy','created','modified','lastPrinted','TotalTime','Company','Manager'}
 for n in list(r):
  if E.QName(n).localname in remove:r.remove(n)
 parts[name]=E.tostring(r,encoding='utf-8',xml_declaration=True,standalone=True)
with ZipFile(PPT,'w',ZIP_DEFLATED) as z:
 for n,data in parts.items():z.writestr(n,data)
print('Updated editable figure source')
