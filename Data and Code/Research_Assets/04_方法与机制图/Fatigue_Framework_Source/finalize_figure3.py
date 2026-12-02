from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
import io,shutil,json,hashlib,re,ast
SRC=Path(__file__).resolve().parent
OUT=SRC.parent
p=OUT/'Figure_3_Fatigue_Framework.pptx'
with ZipFile(p) as z:parts={n:z.read(n) for n in z.namelist()}
A='http://schemas.openxmlformats.org/drawingml/2006/main';C='http://schemas.openxmlformats.org/drawingml/2006/chart';X='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
def xml(r):return E.tostring(r,encoding='utf-8',xml_declaration=True,standalone=True)
fixed=[]
for name in ['ppt/slides/slide1.xml']:
 r=E.fromstring(parts[name])
 for run in r.findall('.//{'+A+'}r'):
  t=run.find('{'+A+'}t')
  if t is None or '°' not in (t.text or ''):continue
  pr=run.find('{'+A+'}rPr');pr.set('lang','en-US');pr.set('altLang','en-US')
  for key in ['latin','ea','cs']:
   q=pr.find('{'+A+'}'+key)
   if q is None:q=E.SubElement(pr,'{'+A+'}'+key)
   q.set('typeface','Times New Roman')
  fonts=[pr.find('{'+A+'}'+key) for key in ['latin','ea','cs']]
  at=min(list(pr).index(q) for q in fonts)
  for q in fonts:pr.remove(q)
  for offset,q in enumerate(fonts):pr.insert(at+offset,q)
  fixed.append(t.text)
 parts[name]=xml(r)
workbook_updates=[]
for i in [1,2]:
 r=E.fromstring(parts[f'ppt/charts/chart{i}.xml']);values={}
 for ref in r.findall('.//{'+C+'}numRef'):
  formula=ref.find('{'+C+'}f').text;match=re.fullmatch(r"Data!\$([A-Z]+)\$(\d+):\$[A-Z]+\$\d+",formula);assert match,formula
  col,start=match.group(1),int(match.group(2))
  for pt in ref.findall('{'+C+'}numCache/{'+C+'}pt'):
   values[f'{col}{start+int(pt.get("idx"))}']=pt.find('{'+C+'}v').text
 rels=E.fromstring(parts[f'ppt/charts/_rels/chart{i}.xml.rels'])
 target=next(n.get('Target') for n in rels if n.get('Type').endswith('/package'))
 import posixpath
 emb=posixpath.normpath('ppt/charts/'+target)
 with ZipFile(io.BytesIO(parts[emb])) as z:wb={n:z.read(n) for n in z.namelist()}
 sh=E.fromstring(wb['xl/worksheets/sheet1.xml'])
 for cell in sh.findall('.//{'+X+'}c'):
  if cell.get('r') in values:cell.find('{'+X+'}v').text=values[cell.get('r')]
 wb['xl/worksheets/sheet1.xml']=xml(sh);buf=io.BytesIO()
 with ZipFile(buf,'w',ZIP_DEFLATED) as z:
  for n,b in wb.items():z.writestr(n,b)
 parts[emb]=buf.getvalue();workbook_updates.append({'chart':i,'cells':values})
for name in ['docProps/core.xml','docProps/app.xml']:
 r=E.fromstring(parts[name])
 for n in list(r):
  if E.QName(n).localname in {'revision','lastModifiedBy','created','modified','lastPrinted','TotalTime','Company','Manager'}:r.remove(n)
 parts[name]=xml(r)
with ZipFile(p,'w',ZIP_DEFLATED) as z:
 for n,b in parts.items():z.writestr(n,b)
print('Updated editable figure source')
