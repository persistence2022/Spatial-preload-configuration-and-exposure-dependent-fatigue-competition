from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
import io,shutil,json,hashlib
SRC=Path(__file__).resolve().parent
OUT=SRC.parent
p=OUT/'Figure_1_Methodology.pptx';raw=p.read_bytes()
with ZipFile(io.BytesIO(raw)) as z:parts={n:z.read(n) for n in z.namelist()}
A='http://schemas.openxmlformats.org/drawingml/2006/main'
r=E.fromstring(parts['ppt/slides/slide1.xml']);fix=[]
for run in r.findall('.//{'+A+'}r'):
    t=run.find('{'+A+'}t')
    if t is None or '°' not in (t.text or ''):continue
    pr=run.find('{'+A+'}rPr');pr.set('lang','en-US');pr.set('altLang','en-US')
    ea=pr.find('{'+A+'}ea')
    if ea is None:
        ea=E.Element('{'+A+'}ea',typeface='Times New Roman');latin=pr.find('{'+A+'}latin');pr.insert(list(pr).index(latin)+1,ea)
    else:ea.set('typeface','Times New Roman')
    fix.append(t.text)
assert len(fix)==2
parts['ppt/slides/slide1.xml']=E.tostring(r,encoding='utf-8',xml_declaration=True,standalone=True)
for name in ['docProps/core.xml','docProps/app.xml']:
    r=E.fromstring(parts[name])
    for n in list(r):
        if E.QName(n).localname in {'revision','lastModifiedBy','created','modified','lastPrinted','TotalTime','Company','Manager'}:r.remove(n)
    parts[name]=E.tostring(r,encoding='utf-8',xml_declaration=True,standalone=True)
with ZipFile(p,'w',ZIP_DEFLATED) as z:
    for n,b in parts.items():z.writestr(n,b)
print('Updated editable figure source')
