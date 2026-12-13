from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
import copy,json,csv,shutil,hashlib,math

SRC=Path(__file__).resolve().parent
OUT=SRC.parent
for name in ['original_method.pptx','spectrum_weights.csv','preload_positions.csv','exposure_plot.csv']:
    if not (SRC/name).is_file():raise FileNotFoundError(SRC/name)
A='http://schemas.openxmlformats.org/drawingml/2006/main';P='http://schemas.openxmlformats.org/presentationml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math'
NS={'a':A,'p':P,'m':M}
def mr(text,style='i'):
    r=E.Element('{'+M+'}r');pr=E.SubElement(r,'{'+M+'}rPr');E.SubElement(pr,'{'+M+'}sty',{'{'+M+'}val':style})
    ar=E.SubElement(r,'{'+A+'}rPr',sz='3000',lang='en-US');E.SubElement(ar,'{'+A+'}latin',typeface='Cambria Math');E.SubElement(r,'{'+M+'}t').text=text
    return r
def sub(base,s,plain=False):
    n=E.Element('{'+M+'}sSub');e=E.SubElement(n,'{'+M+'}e');e.append(mr(base));su=E.SubElement(n,'{'+M+'}sub');su.append(mr(s,'p' if plain else 'i'));return n
def frac(top,bottom):
    n=E.Element('{'+M+'}f');nu=E.SubElement(n,'{'+M+'}num');de=E.SubElement(n,'{'+M+'}den');nu.extend(top);de.extend(bottom);return n
def lower(op,lo):
    n=E.Element('{'+M+'}limLow');e=E.SubElement(n,'{'+M+'}e');e.append(mr(op,'p'));l=E.SubElement(n,'{'+M+'}lim');l.extend(lo);return n
eqs={
'weight_equation':[sub('w','k'),mr('(λ) = '),frac([mr('1−λ')],[mr('K')]),mr(' + '),frac([mr('λ'),sub('n','k')],[mr('W')])],
'point_damage':[sub('D','i'),mr(' = '),lower('∑',[mr('k')]),sub('n','k'),sub('d','i,k')],
'group_envelope':[sub('D','g'),mr(' = '),lower('max',[mr('i∈'),sub('I','g')]),mr(' '),sub('D','i')],
'competition':[mr('C = '),mr('ln','p'),frac([mr('max','p'),mr('('),sub('D','m',True),mr(','),sub('D','s',True),mr(')')],[sub('D','w',True)])],
'severity':[sub('D','n',True),mr(' = '),lower('max',[mr('g')]),mr(' '),sub('D','g')],
'exposure_envelope':[sub('M','g'),mr('(λ) = '),lower('max',[mr('i')]),mr('[(1−λ)'),sub('a','i'),mr('+λ'),sub('b','i'),mr(']')]
}
with ZipFile(SRC/'original_method.pptx') as z:parts={n:z.read(n) for n in z.namelist()}
r=E.fromstring(parts['ppt/slides/slide1.xml']);tree=r.find('p:cSld/p:spTree',NS)
template=None
for node in list(tree):
    nv=node.find('.//p:cNvPr',NS);name=nv.get('name') if nv is not None else ''
    if name=='point_damage':template=copy.deepcopy(node)
    if E.QName(node).localname not in ('nvGrpSpPr','grpSpPr') and name not in ('actual_tower','actual_KK_joint'):tree.remove(node)
assert template is not None
for i,(name,terms) in enumerate(eqs.items(),10001):
    n=copy.deepcopy(template);nv=n.find('.//p:cNvPr',NS);nv.set('id',str(i));nv.set('name',name)
    oms=n.findall('.//m:oMath',NS);assert len(oms)==1
    for e in list(oms[0]):oms[0].remove(e)
    oms[0].extend(terms);tree.append(n)
parts['ppt/slides/slide1.xml']=E.tostring(r,encoding='utf-8',xml_declaration=True,standalone=True)
with ZipFile(SRC/'method_native_seed.pptx','w',ZIP_DEFLATED) as z:
    for n,b in parts.items():z.writestr(n,b)

items=[]
def text(name,t,x,y,w,h=38,size=30,color='17364C',bold=False,align=1):items.append(dict(kind='text',name=name,text=t,x=x,y=y,w=w,h=h,size=size,color=color,bold=bold,align=align))
def line(name,x,y,x2,y2,color='17364C',width=2.3,arrow=False,dash=False):items.append(dict(kind='line',name=name,x=x,y=y,x2=x2,y2=y2,color=color,width=width,arrow=arrow,dash=dash))
def shape(name,x,y,w,h,fill='FFFFFF',stroke='B9C6CD',typ=1,width=1.4):items.append(dict(kind='shape',name=name,x=x,y=y,w=w,h=h,fill=fill,stroke=stroke,type=typ,width=width))
def poly(name,pts,color='0059A3',width=3,dash=False):items.append(dict(kind='polyline',name=name,points=pts,color=color,width=width,dash=dash))
def native(name,x,y,w,h=None,size=32):items.append(dict(kind='native',name=name,x=x,y=y,w=w,h=h,size=size))
def block(name,label,x,y,w,h=56,fill='F1F5F8',size=28):shape(name+'_box',x,y,w,h,fill);text(name+'_text',label,x+8,y+8,w-16,h-12,size,align=2)
def panel(letter,title,x,y,w):text('panel_'+letter,'('+letter+')',x,y,52,45,34,bold=True);text('title_'+letter,title,x+58,y+2,w-58,43,32,bold=True)
def ring(name,cx,cy,ori):
    shape(name+'_outer',cx-57,cy-57,114,114,'F3F6F8','A5B4BF',9)
    shape(name+'_inner',cx-29,cy-29,58,58,'FFFFFF','A5B4BF',9,1)
    rows=list(csv.DictReader((SRC/'preload_positions.csv').open(encoding='utf-8-sig')))
    rr=[r for r in rows if r['group']=='main' and int(r['orientation_deg'])==ori];assert len(rr)==24
    for i,r in enumerate(rr):
        a=math.radians(float(r['angle_deg']));co='E69F00' if float(r['command_N'])<300000 else '616E75'
        shape(name+f'_bolt{i}',cx+45*math.cos(a)-4,cy-45*math.sin(a)-4,8,8,co,co,9,0)
    text(name+'_angle',str(ori)+'°',cx-44,cy-17,88,38,28,bold=True,align=2)


panel('a','Joint and bolt preload',24,20,432)
native('actual_tower',30,112,95)
native('actual_KK_joint',145,95,200)
line('zoom',123,345,160,294,'9DADB7',2,dash=True)
line('main_leader',248,245,350,278,'0059A3',2.6)
line('side_leader',210,202,350,194,'616E75',2.6)
line('weld_leader',222,300,350,366,'007D68',2.6)
text('main_label','24 main\nbolts',352,254,101,72,27,'0059A3')
text('side_label','72 side\nbolts',352,170,92,72,27,'616E75')
text('weld_label','Weld\ntoes',352,345,92,72,27,'007D68')
text('uniform','Uniform main-bolt ratios',36,420,395,size=29,bold=True)
for j,(label,f) in enumerate([('1.00',1),('0.60',.6),('0.30',.3)]):
    x=40+j*132;shape('uniform_bar'+str(j),x,476,112*f,13,'0059A3','0059A3',1,0);text('uniform_ratio'+str(j),label,x,495,113,38,29)
text('spatial','Two matched layouts',36,543,400,size=29,bold=True)
ring('layout45',120,645,45);ring('layout225',330,645,225)
line('spatial_arrow',190,646,256,646,arrow=True,width=3)
text('same_hist','6 at 279.3 kN and 18 at 651.7 kN',30,719,430,38,26,align=2)
text('installation','Equilibrate each layout',30,772,425,40,29,bold=True)
block('seat','Seat',35,826,180);block('pretension','Apply preload',258,826,186)
line('step12',218,855,250,855,arrow=True)
block('permanent','Permanent\nloads',35,914,180,80,size=26);block('lock','Lock adjustment',250,914,208,size=26)
line('step23',351,885,351,906,arrow=True);line('step34',243,943,221,943,arrow=True)

panel('b','Contact response and loading paths',500,20,1060)

block('contact_model','Contact model',505,92,350,58,size=30)
text('contact_condition','Small displacements',507,157,355,size=26)
shape('plate_top',545,218,225,20,'EDF2F5','616E75',1,1.8)
shape('plate_bottom',545,260,225,20,'EDF2F5','616E75',1,1.8)
for x in [581,702]:
    shape('bolt_shaft'+str(x),x,192,14,113,'FFFFFF','0059A3',1,2.4)
    shape('bolt_head'+str(x),x-8,190,30,12,'0059A3','0059A3',1,0)
    shape('bolt_nut'+str(x),x-8,294,30,12,'0059A3','0059A3',1,0)
for x in range(615,685,20):line('normal'+str(x),x,255,x,242,'007D68',2,True)
text('contact_note','Pressure, slip and bolt loads',500,330,360,37,27,align=2)
line('assembly_out0',125,995,125,1018,'616E75',2.5)
line('assembly_out1',125,1018,475,1018,'616E75',2.5)
line('assembly_out2',475,1018,475,120,'616E75',2.5)
line('assembly_out3',475,120,499,120,'616E75',2.5,True)
line('response_trunk',856,121,891,121,'17364C',3)
line('response_fork',891,121,891,353,'17364C',3)
line('response_to_block',891,121,932,121,'17364C',3,True)
line('response_to_map',891,353,932,353,'17364C',3,True)
text('finite_name','Finite loading block',947,90,610,42,31,bold=True)
poly('finite_path',[[980,164],[1175,236],[1370,164]],'0059A3',3.5)
line('finite_axis',965,273,1390,273,'8DA0AD',1.6,True)
text('finite_peak1','+5',950,132,65,size=28);text('finite_min','−5',1154,234,75,size=28);text('finite_peak2','+5',1340,132,65,size=28)
text('path_order','Ordered load states',975,279,410,36,27,align=2)
text('mapped_name','Mapped excursions',947,328,610,42,31,bold=True)
for j in range(7):line('cell_v'+str(j),954+j*21,376,954+j*21,448,'A3B2BB',1.3)
for j in range(4):line('cell_h'+str(j),954,376+j*24,1080,376+j*24,'A3B2BB',1.3)
text('cells','1516 mean–range cells',1100,375,450,38,28)
text('branches','Retrace each branch',1100,418,455,38,27)

line('route_merge1',1517,188,1555,188,'17364C',2.5)
line('route_merge2',1517,414,1555,414,'17364C',2.5)
line('route_merge3',1555,188,1555,500,'17364C',2.5)
line('route_merge4',1555,500,747,500,'17364C',2.5)
line('route_to_points',747,500,747,517,'17364C',2.5,True)

panel('c','Fixed-point accumulation',500,523,490)
shape('fixed_section',530,600,106,106,'FFFFFF','0059A3',9,2.8)
line('fiber_radius',583,653,624,620,'0059A3',2.5,True)
shape('fiber_point',619,615,10,10,'D55E00','D55E00',9,0)
text('section_label','Bolt section',510,715,190,40,28,align=2)
poly('weld_section',[[740,690],[740,631],[827,631],[854,606],[854,690]],'007D68',3)
line('normal_dir',826,632,859,583,'007D68',2.6,True)
shape('toe_point',822,628,9,9,'D55E00','D55E00',9,0)
text('weld_point','DNV / IIW stations',704,715,278,40,28,align=2)
text('fixed_identity','Retain location and direction',503,767,488,36,27,align=2)
block('stress','Signed stress',514,811,210,55,'F1F5F8',28)
block('rainflow','Rainflow',765,811,214,55,'F1F5F8',28)
line('stress_to_rainflow',729,839,758,839,'17364C',2.5,True)
text('bolt_curve','Bolts   EC3 / F1 / W3',520,879,455,34,27,'0059A3')
text('weld_curve','Welds   DNV D',520,918,455,34,27,'007D68')
line('rainflow_to_damage',872,870,872,961,'17364C',2.5,True)
text('cycle_damage_label','Cycle\ndamage',885,883,95,69,26)
native('point_damage',553,968,380,70,36)
line('points_to_groups1',945,1000,1014,1000,'17364C',3.2)
line('points_to_groups2',1014,1000,1014,730,'17364C',3.2)
line('points_to_groups3',1014,730,1140,730,'17364C',3.2,True)
line('points_to_hull',1014,1000,1040,1000,'17364C',3.2,True)

panel('d','Competing damage envelopes',1040,523,535)
for j,(label,col) in enumerate([('Main bolts','0059A3'),('Side bolts','616E75'),('Welds','007D68')]):
    x=1052+j*175;block('group'+str(j),label,x,599,153,51,'F4F7F8',28)
    items[-1]['color']=col
    line('group_arrow'+str(j),x+76,655,1304+76*(j-1),690,col,2.5,True)
native('group_envelope',1145,692,360,78,35)
line('group_to_competition',1295,763,1198,784,'616E75',2.3,True)
line('group_to_severity',1331,763,1470,792,'616E75',2.3,True)
native('competition',1033,790,315,97,33)
native('severity',1377,803,195,78,32)
text('relative','Bolt–weld competition',1038,892,285,36,27,align=2)
text('absolute','Joint severity',1350,892,233,36,27,align=2)

text('exact_name','Exact exposure envelope',1062,947,510,40,29,bold=True)
native('exposure_envelope',1046,993,536,70,31)


text('weight_title','Normalized weights',505,381,355,36,28,bold=True)
native('weight_equation',503,411,367,78,28)
line('weights_out1',857,448,885,448,'B67A00',2.5)
line('weights_out2',885,448,885,484,'B67A00',2.5)
line('weights_out3',885,484,1548,484,'B67A00',2.5)
line('weights_resume',1562,484,1585,484,'B67A00',2.5)
line('weights_out4',1585,484,1585,1028,'B67A00',2.5)
line('weights_to_hull',1585,1028,1545,1028,'B67A00',2.5,True)


panel('e','Verification and sensitivity analysis',24,1083,1550)
for j,(lab,col) in enumerate([('Equilibrium and\nsection forces','616E75'),('Resolution and\nloading branch','616E75'),('Rainflow and\nenvelope checks','616E75'),('Paired perturbations\nand capacity scenarios','007D68')]):
    x=28+j*392;block('verify'+str(j),lab,x,1139,370,80,'F3F6F8',27)
for j,x in enumerate([230,680,1260]):line('check_branch'+str(j),x,1071,x,1046,'98AAB5',2,True,True)


notes='''The tower and KK joint are editable drawings from original_method.pptx. Main-bolt azimuths and command magnitudes in panel (a) use preload_positions.csv. The double arrow compares independent layouts. The three uniform cases and the two matched layouts each undergo the same four assembly steps.
Panel (b) shows the small-displacement contact model and the prescribed load coordinate. The grid represents the mean–range domain of spectrum_weights.csv. Mapped excursions retrace one branch. The weight parameter allocates normalized exposure between equal bin and source count.
Panel (c) follows the fixed-point fatigue assessment in the manuscript and Fig. 3. EC3, F1 and W3 specify bolt resistance. The DNV and IIW weld stress definitions use the DNV D curve.
Panel (d) compares the maximum bolt and weld damage after pointwise accumulation. The lower equation gives the upper envelope under normalized exposure, with endpoint contributions defined for the same material point.
Panel (e) links the equilibrium, discretization, rainflow and envelope checks to the paired direction tests and conditional capacity scenarios in the article and Supplementary Information.'''
caption='''Fig. 1. Fatigue assessment of a bolted-welded KK joint. (a) Uniform preload and matched layouts with six lower-preload bolts in amber. (b) Contact analysis under a finite block and excursions mapped from 1516 occupied mean–range cells. (c) Rainflow damage at fixed bolt fibres and weld stations. (d) Population maxima, bolt–weld competition and the exposure envelope. (e) Mechanical checks, resolution tests and sensitivity to response branch, perturbations and capacity. Amber lines carry exposure weights. Dashed arrows identify checks.'''
(OUT/'Figure_1_Caption.txt').write_text(caption+'\n','utf-8')
(SRC/'methodology_layout.json').write_text(json.dumps({'width':1600,'height':1230,'objects':items,'notes':notes},ensure_ascii=False,indent=2),'utf-8')
print('Prepared native geometry, six Office equations, method layout and caption')
