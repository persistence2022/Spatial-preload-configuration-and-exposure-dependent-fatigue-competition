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
def poly(name,pts,color='0063B8',width=3,dash=False):items.append(dict(kind='polyline',name=name,points=pts,color=color,width=width,dash=dash))
def native(name,x,y,w,h=None,size=32):items.append(dict(kind='native',name=name,x=x,y=y,w=w,h=h,size=size))
def block(name,label,x,y,w,h=56,fill='F1F5F8',size=28):shape(name+'_box',x,y,w,h,fill);text(name+'_text',label,x+8,y+8,w-16,h-12,size,align=2)
def panel(letter,title,x,y,w):text('panel_'+letter,'('+letter+')',x,y,52,45,34,bold=True);text('title_'+letter,title,x+58,y+2,w-58,43,32,bold=True)
def ring(name,cx,cy,ori):
    shape(name+'_outer',cx-57,cy-57,114,114,'F3F6F8','A5B4BF',9)
    shape(name+'_inner',cx-29,cy-29,58,58,'FFFFFF','A5B4BF',9,1)
    rows=list(csv.DictReader((SRC/'preload_positions.csv').open(encoding='utf-8-sig')))
    rr=[r for r in rows if r['group']=='main' and int(r['orientation_deg'])==ori];assert len(rr)==24
    for i,r in enumerate(rr):
        a=math.radians(float(r['angle_deg']));co='E69F00' if float(r['command_N'])<300000 else '617889'
        shape(name+f'_bolt{i}',cx+45*math.cos(a)-4,cy-45*math.sin(a)-4,8,8,co,co,9,0)
    text(name+'_angle',str(ori)+'°',cx-44,cy-17,88,38,28,bold=True,align=2)

                                                              
panel('a','Joint and preload state',24,20,432)
native('actual_tower',30,112,95)
native('actual_KK_joint',145,95,200)
line('zoom',123,345,160,294,'9DADB7',2,dash=True)
line('main_leader',248,245,350,278,'0063B8',2.6)
line('side_leader',210,202,350,194,'617889',2.6)
line('weld_leader',222,300,350,366,'008776',2.6)
text('main_label','24 main\nbolts',352,254,101,72,27,'0063B8')
text('side_label','72 side\nbolts',352,170,92,72,27,'617889')
text('weld_label','Weld\ntoes',352,345,92,72,27,'008776')
text('uniform','Uniform command ratios',36,420,395,size=29,bold=True)
for j,(label,f) in enumerate([('1.00',1),('0.60',.6),('0.30',.3)]):
    x=40+j*132;shape('uniform_bar'+str(j),x,476,112*f,13,'0063B8','0063B8',1,0);text('uniform_ratio'+str(j),label,x,495,113,38,29)
text('spatial','Matched spatial layouts',36,543,400,size=29,bold=True)
ring('layout45',120,645,45);ring('layout225',330,645,225)
line('spatial_arrow',190,646,256,646,arrow=True,width=3)
text('same_hist','Same mean and command histogram',30,719,430,38,26,align=2)
text('installation','Independent four-step assembly',30,772,425,40,29,bold=True)
block('seat','Seat',35,826,180);block('pretension','Apply preload',258,826,186)
line('step12',218,855,250,855,arrow=True)
block('permanent','Permanent\nloads',35,914,180,80,size=26);block('lock','Fix adjustment',258,914,186,size=27)
line('step23',351,885,351,906,arrow=True);line('step34',250,943,221,943,arrow=True)

panel('b','Contact response and exposure routes',500,20,1060)
                                                                                         
block('contact_model','Contact finite elements',505,92,350,58,size=30)
text('contact_condition','Small-displacement geometry',507,157,355,size=26)
shape('plate_top',545,218,225,20,'EDF2F5','617889',1,1.8)
shape('plate_bottom',545,260,225,20,'EDF2F5','617889',1,1.8)
for x in [581,702]:
    shape('bolt_shaft'+str(x),x,192,14,113,'FFFFFF','0063B8',1,2.4)
    shape('bolt_head'+str(x),x-8,190,30,12,'0063B8','0063B8',1,0)
    shape('bolt_nut'+str(x),x-8,294,30,12,'0063B8','0063B8',1,0)
for x in range(615,685,20):line('normal'+str(x),x,255,x,242,'008776',2,True)
text('contact_note','Contact, slip and bolt resultants',500,330,360,37,27,align=2)
line('assembly_out0',125,995,125,1018,'617889',2.5)
line('assembly_out1',125,1018,475,1018,'617889',2.5)
line('assembly_out2',475,1018,475,120,'617889',2.5)
line('assembly_out3',475,120,499,120,'617889',2.5,True)
line('response_trunk',856,121,891,121,'17364C',3)
line('response_fork',891,121,891,314,'17364C',3)
line('response_to_block',891,121,932,121,'17364C',3,True)
line('response_to_map',891,314,932,314,'17364C',3,True)
text('finite_name','Finite-block response',947,90,610,42,31,bold=True)
poly('finite_path',[[980,164],[1175,236],[1370,164]],'0063B8',3.5)
line('finite_axis',965,246,1390,246,'8DA0AD',1.6,True)
text('finite_peak1','+5',950,132,65,size=28);text('finite_min','−5',1145,237,75,size=28);text('finite_peak2','+5',1340,132,65,size=28)
text('path_order','Ordered accepted states',1015,273,410,36,27,align=2)
text('mapped_name','Mapped closed excursions',947,328,610,42,31,bold=True)
for j in range(7):line('cell_v'+str(j),954+j*21,376,954+j*21,448,'A3B2BB',1.3)
for j in range(4):line('cell_h'+str(j),954,376+j*24,1080,376+j*24,'A3B2BB',1.3)
text('cells','1516 populated cells',1100,375,450,38,28)
text('branches','Branch-specific excursions',1100,418,455,38,27)
                                                                         
line('route_merge1',1517,188,1555,188,'17364C',2.5)
line('route_merge2',1517,414,1555,414,'17364C',2.5)
line('route_merge3',1555,188,1555,500,'17364C',2.5)
line('route_merge4',1555,500,747,500,'17364C',2.5)
line('route_to_points',747,500,747,517,'17364C',2.5,True)

panel('c','Fixed-point fatigue',500,523,490)
shape('fixed_section',530,600,106,106,'FFFFFF','0063B8',9,2.8)
line('fiber_radius',583,653,624,620,'0063B8',2.5,True)
shape('fiber_point',619,615,10,10,'D55E00','D55E00',9,0)
text('section_label','Bolt section',510,715,190,40,28,align=2)
poly('weld_section',[[740,690],[740,631],[827,631],[854,606],[854,690]],'008776',3)
line('normal_dir',826,632,859,583,'008776',2.6,True)
shape('toe_point',822,628,9,9,'D55E00','D55E00',9,0)
text('weld_point','DNV / IIW stations',704,715,278,40,28,align=2)
text('fixed_identity','Fixed location and material direction',503,767,488,36,27,align=2)
block('stress','Signed stress',514,811,210,55,'F1F5F8',28)
block('rainflow','Rainflow',765,811,214,55,'F1F5F8',28)
line('stress_to_rainflow',729,839,758,839,'17364C',2.5,True)
text('bolt_curve','Bolts   EC3 / F1 / W3',520,879,455,34,27,'0063B8')
text('weld_curve','Welds   DNV D',520,918,455,34,27,'008776')
line('rainflow_to_damage',872,870,872,961,'17364C',2.5,True)
text('cycle_damage_label','Cycle\ndamage',885,883,95,69,26)
native('point_damage',553,968,380,70,36)
line('points_to_groups1',945,1000,1014,1000,'17364C',3.2)
line('points_to_groups2',1014,1000,1014,730,'17364C',3.2)
line('points_to_groups3',1014,730,1140,730,'17364C',3.2,True)
line('points_to_hull',1014,1000,1040,1000,'17364C',3.2,True)

panel('d','Selection and decision',1040,523,535)
for j,(label,col) in enumerate([('Main','0063B8'),('Side','617889'),('Weld','008776')]):
    x=1052+j*175;block('group'+str(j),label,x,599,153,51,'F4F7F8',28)
    line('group_arrow'+str(j),x+76,655,1304,690,col,2,True)
native('group_envelope',1145,692,360,78,35)
line('group_to_competition',1295,763,1198,784,'617889',2.3,True)
line('group_to_severity',1331,763,1470,792,'617889',2.3,True)
native('competition',1050,790,315,97,33)
native('severity',1383,803,195,78,32)
text('relative','Relative control',1047,892,285,36,27,align=2)
text('absolute','Joint severity',1350,892,233,36,27,align=2)
                                                                              
text('exact_name','Exact exposure envelope',1062,947,510,40,29,bold=True)
native('exposure_envelope',1046,993,536,70,31)

                                                                                             
text('weight_title','Exposure allocation',505,381,355,36,28,bold=True)
native('weight_equation',503,411,367,78,28)
line('weights_out1',857,448,885,448,'B67A00',2.5)
line('weights_out2',885,448,885,484,'B67A00',2.5)
line('weights_out3',885,484,1585,484,'B67A00',2.5)
line('weights_out4',1585,484,1585,1028,'B67A00',2.5)
line('weights_to_hull',1585,1028,1545,1028,'B67A00',2.5,True)

                                              
panel('e','Verification and engineering interpretation',24,1083,1550)
for j,(lab,col) in enumerate([('Balance and\nsection controls','617889'),('Pointwise resolution\nand branch contrasts','617889'),('Rainflow and\nexact-hull cross-checks','617889'),('Attribution, margins and\nconditional capacity','008776')]):
    x=30+j*395;block('verify'+str(j),lab,x,1143,378,80,'F3F6F8',26)
for j,x in enumerate([230,680,1260]):line('check_branch'+str(j),x,1071,x,1046,'98AAB5',2,True,True)

                                                                
notes='''Materials and method correspondence
The engineering tower and KK-joint geometry are retained as editable shapes from the delivered Figure 1. Panel (a) follows Main Manuscript Sections 2.1 and 2.2. The 45 and 225 degree layouts use the actual 24 registered main-bolt azimuths in sources/preload_positions.csv. They retain the same command histogram. Uniform command ratios are 1.00, 0.60 and 0.30. The four assembly steps are seating, application of preload, fixing of section adjustment and application of permanent loads. Each state is independently equilibrated.
Panel (b) follows Sections 2.3 and 2.4. The plate and bolt drawing is an editable schematic of contact support, not a new finite-element result. The finite q path is prescribed. The uncolored grid is the mean-range bin domain and is not a measured occupancy map. The 1516 mapped mean-range cells have source-count and equal-bin weights and preserve the selected response branch. The exposure parameter is allocation, not chronological service time.
Panel (c) follows Section 2.5 and Figure 3. Bolt fiber and weld-station icons are schematic. Material-point identity and direction remain fixed during signed stress reconstruction, rainflow counting and damage accumulation. EC3, F1 and W3 are bolt-resistance alternatives. DNV and IIW sampling choices use the DNV D weld resistance curve. No unimplemented AI module or damage-relaxation feedback is included.
Panel (d) follows Sections 2.5 and 2.6. Finite accumulated damage D is distinct from normalized exposure damage M. The all-bolt envelope is the larger of main-bolt and side-bolt envelopes. Exact affine upper envelopes retain every candidate material point. Source-cell attribution, structured population perturbations and conditional capacity scenarios interpret exposure and classification margins.
Panel (e) follows Section 2.7 and Supplementary Methods S1 and S6-S8. Mechanical balance, section controls, resolution comparisons, independent rainflow and exact-hull evaluation supply checks rather than a claim of universal pointwise convergence. Arrows show data dependencies and verification links, not an automated feedback controller.
The final manuscript and Supplementary Information define all numerical conditions. Original structural shapes and data are retained in sources. All ordinary text uses Times New Roman and the six mathematical objects are editable Office equations. The layout is designed for a 171 to 190 mm manuscript width.
'''
caption='''Fig. 1. Structural response and fixed-material-point fatigue assessment workflow. (a) Bolted-welded KK joint, uniform and spatial preload commands, and independent four-step assembly. Main bolts, side bolts and welds define three fatigue populations. (b) The contact model resolves responses along the prescribed +5 to −5 to +5 service-load path and supports branch-specific excursions mapped from 1516 populated mean–range cells. The grid denotes the bin domain. The allocation parameter λ mixes equal-bin and source-count weights, where K is the cell count, nₖ the source multiplicity and W their sum. (c) Signed stresses at fixed bolt fibers and DNV or IIW weld stations are rainflow-counted and accumulated as point damage Dᵢ. EC3, F1 and W3 denote bolt-resistance alternatives, while welds use the DNV D curve. (d) Population maxima Dg determine the bolt–weld competition index C and joint severity Dₙ. The normalized exposure envelope Mg preserves point identity, with aᵢ and bᵢ denoting equal-bin and source-count endpoint damage per unit exposure. (e) Mechanical and numerical checks accompany source-cell attribution, classification margins and conditional capacity scenarios to support location-specific assessment. Subscripts m, s and w denote main bolts, side bolts and welds. Solid arrows show analysis dependencies, amber arrows carry normalized exposure weights, and dashed arrows identify verification links.'''
(OUT/'Figure_1_Caption.txt').write_text(caption+'\n','utf-8')
(SRC/'methodology_layout.json').write_text(json.dumps({'width':1600,'height':1230,'objects':items,'notes':notes},ensure_ascii=False,indent=2),'utf-8')
print('Prepared native geometry, six Office equations, method layout and caption')
