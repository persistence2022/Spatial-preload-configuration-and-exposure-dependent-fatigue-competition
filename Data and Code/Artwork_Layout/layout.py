from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
import copy,shutil
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
M='{http://schemas.openxmlformats.org/officeDocument/2006/math}'
Z=12700
navy='17364C';main='005CA8';side='5F7079';weld='007D69';ochre='A66300';orange='CE5004';violet='8D4FA8'
palette={'0063B8':main,'0059A3':main,'617889':side,'616E75':side,'667780':side,'007D68':weld,'008776':weld,'05755C':weld,'D15714':orange,'D55E00':orange,'B67A00':ochre,'996800':ochre,'C18400':ochre}
def coord(x):return str(round(x*Z))
def read(f):
 global parts,tree,doc,sp,ids
 with ZipFile(f) as z:parts={n:z.read(n) for n in z.namelist()}
 doc=E.fromstring(parts['ppt/slides/slide1.xml']);tree=doc.find('.//'+P+'spTree')
 sp=[a for a in tree if a.find('.//'+P+'cNvPr')is not None and a.find('.//{*}xfrm')is not None]
 ids=max(int(x.get('id')) for x in doc.iter(P+'cNvPr'))
 for n in doc.iter(A+'srgbClr'):n.set('val',palette.get(n.get('val'),n.get('val')))
 for n in doc.iter(A+'latin'):
  if n.get('typeface') not in ['Cambria Math','+mj-lt','+mn-lt']:n.set('typeface','Times New Roman')
def el(k):return sp[k]if isinstance(k,int)else k
def move(k,x=None,y=None,w=None,h=None):
 for n,vals,keys in zip(list(el(k).find('.//{*}xfrm'))[:2],[(x,y),(w,h)],[('x','y'),('cx','cy')]):
  for a,v in zip(keys,vals):
   if v is not None:n.set(a,coord(v))
def line(k,x,y,X,Y,colour=navy,width=2.5,arrow=False,dash=False,both=False):
 b=el(k);tf=b.find('.//{*}xfrm')
 for n,d in [('flipH',x>X),('flipV',y>Y)]:tf.set(n,str(int(d)))
 move(k,min(x,X),min(y,Y),abs(X-x),abs(Y-y))
 ln=b.find('.//'+A+'ln');ln.clear();ln.set('w',coord(width));E.SubElement(E.SubElement(ln,A+'solidFill'),A+'srgbClr',val=colour)
 E.SubElement(ln,A+'prstDash',val='dash' if dash else 'solid')
 if both:E.SubElement(ln,A+'headEnd',type='arrow')
 if arrow:E.SubElement(ln,A+'tailEnd',type='arrow')
def clone(k,name):
 global ids
 root=el(k);a=copy.deepcopy(root)
 for n in a.iter(P+'cNvPr'):ids+=1;n.set('id',str(ids));n.set('name',name)
 for n in list(a.iter(A+'extLst')):n.getparent().remove(n)
 tree.append(a)
 return a
def duplicate(k,name,*args,**kw):
 a=clone(k,name);line(a,*args,**kw)
def drop(*keys):
 for k in keys:tree.remove(el(k))
def color(k,c):
 for n in el(k).iter(A+'srgbClr'):n.set('val',c)
def txt(k,text=None,x=None,y=None,w=None,h=None,sz=None,align='ctr',bold=None,colour=None):
 b=el(k);move(b,x,y,w,h);body=b.find(P+'txBody');p=body.find(A+'p')
 if text is not None:
  for old in body.findall(A+'p'):body.remove(old)
  for row in text.split('\n'):
   q=copy.deepcopy(p);r=q.find(A+'r')
   r.find(A+'t').text=row
   for rr in q.findall(A+'r')[1:]:q.remove(rr)
   body.append(q)
 for q in body.iter(A+'p'):
  a=q.find(A+'pPr')
  if a is None:a=E.Element(A+'pPr');q.insert(0,a)
  if align:a.set('algn',align)
 for n in body.iter(A+'rPr'):
  if sz:n.set('sz',str(round(sz*100)))
  if bold is not None:n.set('b',str(int(bold)))
  n.set('lang','en-US');n.set('altLang','en-US')
  if n.find(A+'ea')is not None:n.find(A+'ea').set('typeface','Times New Roman')
 if colour:color(k,colour)
def refer(k,key):
 return next(q for q in el(k) if q.find('.//'+P+'cNvPr')is not None and q.find('.//'+P+'cNvPr').get('name')==key)
def xml(d):return E.tostring(d,encoding='UTF-8',xml_declaration=True,standalone=True)
def save(f):
 parts['ppt/slides/slide1.xml']=xml(doc)
 with ZipFile(f,'w',ZIP_DEFLATED)as z:
  for n,v in parts.items():z.writestr(n,v)
def chart(i,sz):
 key=f'ppt/charts/chart{i}.xml';d=E.fromstring(parts[key])
 for n in d.iter(A+'srgbClr'):n.set('val',palette.get(n.get('val'),n.get('val')))
 for n in d.iter(A+'defRPr'):
  if n.get('sz')and int(n.get('sz'))>=2100:n.set('sz',str(int(sz*100)))
 for x in d.findall('.//{*}catAx')+d.findall('.//{*}valAx'):
  for n in x.iter(A+'ln'):n.set('w',coord(sz*.082))
 return key,d
def method():
 for k in (8,41,68,88,111):txt(k,sz=30,bold=True,align='l')
 for k in (9,42,69,89):txt(k,sz=30,bold=True,align='l')
 txt(9,'Joint and preload',x=73,align='l')
 txt(42,'Contact response and loading paths',x=550,align='l')
 txt(69,'Fixed-point damage',x=550,align='l')
 txt(89,'Competing envelopes',x=1090,align='l')
 for k in (17,24,29):txt(k,sz=28,align='l')
 for j,(x,c,l) in enumerate([(96,side,112),(228,orange,67.2),(360,main,33.6)]):
  k=18+j*2;move(k,x-l/2,None,l);color(k,c);txt(k+1,x=x-56,w=112,sz=26)
 txt(24,'Matched preload layouts',x=34,align='l')
 txt(28,'6 × 279.3 kN and 18 × 651.7 kN',x=25,w=418,sz=26)
 txt(29,'Equilibrate each layout',x=34,align='l')
 txt(38,'Fix adjustment',sz=26)
 txt(36,'Permanent\nloads',y=918,sz=26)
 txt(45,'Small displacements',x=500,sz=26)
 txt(47,'Pressure, slip and bolt forces',x=495,w=370,y=327,sz=26)
 txt(104,'Normalised weights',x=501,w=360,y=370,sz=28,bold=True,colour=ochre)
 move(2,500,410,366)
 txt(56,'Finite loading block',x=944,y=92,sz=28,align='l')
 move(57,944,136,493,141)
 txt(58,'Ordered load states',x=977,w=443,y=273,sz=26)
 txt(59,'Mapped excursions',x=944,y=325,sz=28,align='l')
 move(60,946,371,128,76);txt(61,'1516 mean–range cells',x=1092,y=371,w=360,sz=26,align='l')
 txt(62,'Retrace each branch',x=1092,y=410,w=360,sz=26,align='l')
 line(63,1413,206,1515,206,width=2.8)
 line(64,1355,402,1515,402,width=2.8)
 line(65,1515,206,1515,468,width=2.8)
 line(66,1515,468,963,468,width=2.8)
 line(67,963,468,963,581,width=2.8,arrow=True)
 line(105,840,449,888,449,ochre,2.7)
 line(106,888,449,888,490,ochre,2.7)
 line(107,888,490,956,490,ochre,2.7)
 line(108,970,490,1577,490,ochre,2.7)
 line(109,1577,490,1577,1005,ochre,2.7)
 line(110,1577,1005,1507,1005,ochre,2.7,True)
 move(70,550,594);move(72,790,594)
 txt(71,'Bolt section',508,713,190,39,26)
 txt(73,'DNV / IIW stations',703,713,288,39,26)
 txt(74,'Retain location and direction',505,761,485,39,26)
 txt(80,'Bolts   EC3 / F1 / W3',520,881,323,35,26,'l')
 txt(81,'Welds   DNV D',520,921,323,35,26,'l')
 line(82,872,871,872,986,width=2.6,arrow=True)
 txt(83,'Cycle\ndamage',884,884,105,72,26)
 move(3,561,968,328)
 line(84,900,1000,1014,1000,width=2.8)
 txt(103,'Exact exposure envelope',1058,941,465,38,28,align='l')
 move(7,1038,986,482,76)
 txt(101,'Bolt–weld competition',1032,892,307,36,26)
 txt(102,'Joint severity',1343,892,236,36,26)
 for k,j in [(91,main),(94,side),(97,weld)]:
  txt(k,sz=26,colour=j);color(k+1,j)
 for k in (121,122,123):drop(k)
 txt(111,'(e)',24,1119,45,40,30,'l',True)
 txt(112,'Verification\nand sensitivity',74,1119,206,83,28,'l',True)
 for j,(x,w,t) in enumerate([(288,290,'Equilibrium and\nsection forces'),(607,299,'Resolution and\nloading branch'),(935,282,'Rainflow and\nenvelope checks'),(1246,335,'Paired perturbations\nand capacity scenarios')]):
  move(113+2*j,x,1113,w,88);txt(114+2*j,t,x+4,1123,w-8,74,26)
  duplicate(51,'verify_'+str(j),x+w/2,1110,x+w/2,1055,side,2.4,True,True)
def selection():
 for k in (20,21,22,23):txt(k,sz=28,bold=True,align='l')
 for k,p in [(24,'A'),(25,'B')]:
  group=el(k);axis=refer(k,'fiber_'+p+'_name');x=230 if p=='A'else 575
  txt(axis,p,x+(-118 if p=='A'else 78),109,39,34,27,bold=True)
  txt(refer(k,'fiber_'+p+'_identity'),sz=25)
  if k==25:
   for n in group.iter(A+'srgbClr'):
    if n.get('val')==weld:n.set('val',violet)
 txt(26,'Fixed section and fibre throughout each excursion',x=35,w=682,sz=25)
 txt(27,'Signed stress',x=62,w=180,sz=25)
 txt(29,'Rainflow',x=297,w=125,sz=25)
 duplicate(28,'cycle_to_damage',429,507,465,507,width=2.4,arrow=True)
 move(3,475,473,241)
 txt(30,'Main bolts, W3, descending branch, preload ratio 0.30',x=809,w=670,y=61,sz=25)
 for k in (32,39):
  c=main if k==32 else violet;txt(k,'Point '+('A'if k==32 else 'B'),x=782,w=125,sz=26,colour=c)
  for j in (2,4):txt(k+j,sz=27,colour=c)
 txt(55,'Sum of column maxima',802,467,450,39,25,'l')
 txt(56,'+49.7400%',1266,464,205,40,28,bold=True)
 txt(57,'Largest row sum',798,508,224,34,25,'l')
 line(58,998,526,1040,526,width=2.3,arrow=True)
 move(17,1044,501)
 txt(59,'Matched layouts, EC3 bolts and DNV sector search',67,589,645,36,25)
 txt(68,'Welds govern both layouts',1062,688,383,36,25,colour=weld)
 txt(69,'45°',976,746,80,35,25,colour=main)
 txt(70,'225°',1267,859,100,35,25,colour=violet)
 txt(60,'45°',441,686,76,35,25)
 txt(62,'225°',595,686,98,35,25)
 for k,x in ((61,372),(63,528)):
  for j,c in enumerate((main,side,weld)):
   a=k if j==0 else clone(k,'legend_'+str(k)+'_'+str(j))
   move(a,x+22*j,694,19,18)
   for n in el(a).findall('.//'+P+'spPr/'+A+'solidFill/'+A+'srgbClr'):n.set('val',c if k==63 else ['A6C6E1','C7D1D4','A6D3CA'][j])
   for n in el(a).findall('.//'+A+'ln/'+A+'solidFill/'+A+'srgbClr'):n.set('val',c)
 txt(67,'45°             225°',461,1007,248,37,25)
 key,d=chart(1,25)
 gap=d.find('.//{*}gapWidth');gap.set('val','46')
 gap.addnext(E.Element(gap.tag.replace('gapWidth','overlap'),val='-52'))
 move(18,60,719,660,234)
 parts[key]=xml(d)
 key,d=chart(2,25)
 series=d.findall('.//{*}ser')
 for n in series[1].iter(A+'srgbClr'):n.set('val',violet)
 for n in series[2].iter(A+'srgbClr'):n.set('val',side)
 parts[key]=xml(d)
 line(71,1040,801,1186,851,side,3.1,True)

def stress():
 for k in (0,16,37):txt(k,sz=9.65,align='l',bold=True,colour=navy)
 for k in (6,8,10,12,14):txt(k,sz=8.6,align=None)
 txt(14,'Prescribed preload at installation',x=10,w=209)
 txt(6,'24 main bolts',x=170,y=113,w=66,sz=8.6,colour=main)
 txt(8,'72 side bolts',x=3,y=80,w=52,sz=8.6,colour=side)
 line(7,22,93,93,116,side,.80)
 txt(12,'Flange contact',x=6,y=182,w=85,sz=8.6,colour=orange)
 txt(10,'Weld toes',x=169,y=215,w=68,sz=8.6,colour=weld)
 line(11,45,180,105,149,orange,.75)
 line(13,93,151,105,149,orange,1.05,True)
 line(15,213,139,243,139,navy,1.12,True)
 for k in (4,26,34,44):
  for m in el(k).iter(M+'t'):
   m.text=m.text.replace('(t)','(τ)').replace('p','i').replace('ik','i,k')
  for n in el(k).iter(A+'rPr'):n.set('sz','900')
 txt(20,'i',316,36,10,12,9)
 txt(32,'i',302,136,10,12,9)
 for k,n in [(23,'1'),(24,'2')]:
  txt(k,n,sz=8.6)
  for t in el(k).iter(A+'rPr'):t.set('i','0')
 move(24,286,19)
 txt(25,'Fixed bolt fibre',332,38,168,14,8.6,colour=main)
 move(26,329,57,177)
 txt(33,'Fixed weld station',332,105,168,14,8.6,colour=weld)
 move(34,329,124,177)
 txt(35,'Retain location and stress direction',266,154,234,14,8.6)
 line(36,383,170,383,188,side,.85,True)
 txt(37,'(c)',10+242,185,17,15,9.65,'l',True)
 for j,(x,t,c) in enumerate([(297,'Stress ranges',navy),(383,'S–N curve',main),(468,'Cycle counts',ochre)]):
  txt(38+2*j,t,x-40,193,80,14,8.6,colour=c)
  line(39+2*j,x,207,383+(j-1)*24,224,c,.78,True)
 move(44,324,224,118,32)
 txt(45,'Fixed-point damage',255,264,99,16,8.6)
 duplicate(15,'group_selection',349,270,372,270,navy,.85,True)
 txt(clone(45,'population_maximum'),'Population maximum',375,264,122,16,8.6)
 txt(clone(45,'population_names'),'Main bolts, side bolts and welds',278,283,213,15,8.6)
def abstract():
 txt(8,'Spatial preload patterns can shift fatigue control from welds to bolts',36,14,1390,54,42,'l',True)
 txt(9,'Bolted-welded KK joint in a lattice wind turbine tower',39,75,1350,42,27,'l',False,side)
 for k,x,w,t in ((11,29,422,'Coupled load transfer'),(20,502,450,'Weak-sector relocation'),(39,978,447,'Accumulate, then select')):
  txt(k,t,x,132,w,42,31,bold=True)
 for k,y,c in [(13,248,side),(15,360,main),(17,481,weld)]:txt(k,x=404,y=y,w=74,h=75,sz=25,align='l',colour=c)
 line(16,250,454,396,485,weld,2.2)
 line(12,238,328,396,279,side,2.2)
 line(14,290,384,396,391,main,2.2)
 txt(18,'Bolt–weld competition',21,599,443,47,30,bold=True)
 move(4,36,654,415,117)
 txt(19,'Main bolts',32,782,136,40,24,colour=main)
 for j,(x,t,c) in enumerate([(171,'Side bolts',side),(307,'Welds',weld)]):
  txt(clone(19,'group_'+str(j)),t,x,782,131,40,24,colour=c)
 for x,c in [(102,main),(237,side),(373,weld)]:
  duplicate(14,'label_link_'+str(x),x-29,778,x+29,778,c,3.2)
 txt(24,'Same nominal mean and histogram',501,331,455,40,25,colour=navy)
 txt(26,'6 × 279.3 kN',533,375,171,34,24,align='l');move(25,508,386,14,14)
 txt(28,'18 × 651.7 kN',757,375,190,34,24,align='l');move(27,732,386,14,14)
 txt(29,'Change in joint damage (%)',510,419,432,35,25,align='l')
 txt(30,'Change in competition index',533,721,444,34,25)
 for j,(k,x,t)in enumerate([(31,591,'EC3'),(33,709,'F1'),(35,802,'W3')]):
  move(k,x,760,12,12);txt(k+1,t,x+21,751,76,34,24,align='l')
 txt(37,'Bolt-to-weld damage ratio rose in 12/12\nControl shifted to main bolts in 4/12',486,792,492,74,27,bold=True)
 txt(38,'Peak joint damage fell in 8/12',490,860,475,34,24,colour=navy)
 txt(40,'Retain each material point',997,188,414,39,26,colour=navy)
 txt(41,'Damage per normalised exposure',989,237,425,35,25,align='l')
 txt(43,'Source-count mixture fraction',1007,591,405,34,25)
 for j,(k,t)in enumerate([(45,'Material-point lines'),(47,'Fixed-point envelope'),(49,'Mixed endpoint maxima')]):
  txt(k,t,1091,632+j*34,318,34,24,align='l')
  move(k-1,1026,647+j*34,49,0)
 for n in el(48).iter(A+'prstDash'):n.set('val','dot')
 txt(50,'+49.7400%',998,745,401,57,38,bold=True)
 txt(51,'Peak overestimate',998,793,401,36,27)
 txt(52,'Main bolts at 30% nominal preload\nDescending branch, W3 resistance',983,830,436,67,24,colour=navy)
 for j,x in enumerate((483,974)):duplicate(14,'column_'+str(j),x,136,x,882,'CEDAE1',1.6)
 for i in [1,2]:
  key,d=chart(i,24);parts[key]=xml(d)

folder=Path('Research_Assets')/'04_方法与机制图'
SOURCES={
 'Figure01':folder/'Figure01_Method.pptx',
 'Figure03':folder/'Mechanism02_Selection.pptx',
 'FigureS34':folder/'Figure03_MechanicalInterpretation.pptx',
 'Graphical_Abstract':Path('Graphical_Abstract/Artwork_Source/Graphical_Abstract.pptx')
}
TASKS={
 'Figure01':('verify_3',method),
 'Figure03':('cycle_to_damage',selection),
 'FigureS34':('group_selection',stress),
 'Graphical_Abstract':('column_0',abstract)
}
def prepare(key,file,target):
 if target.exists():raise FileExistsError(target)
 read(file)
 names={n.get('name') for n in doc.iter(P+'cNvPr')}
 marker,fn=TASKS[key]
 if marker in names:
  shutil.copyfile(file,target)
 else:
  fn();save(target)
