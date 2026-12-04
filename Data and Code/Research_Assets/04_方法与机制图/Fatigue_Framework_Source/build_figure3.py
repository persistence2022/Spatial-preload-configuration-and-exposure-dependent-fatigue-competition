from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as E
from openpyxl import Workbook
from fractions import Fraction as F
import csv, json, copy, io, shutil, math, ast

SRC=Path(__file__).resolve().parent
OUT=SRC.parent
for name in ['fixed_point_contribution_matrix.csv','fixed_point_envelope_detail.csv','spatial_population_example.csv','plot_values.json','original_figure3.pptx','methodology_math.pptx','chart_source.pptx','native_chart_helpers.py']:
    if not (SRC/name).is_file():raise FileNotFoundError(SRC/name)
spatial=list(csv.DictReader((SRC/'spatial_population_example.csv').open(encoding='utf-8-sig')))
matrix=list(csv.DictReader((SRC/'fixed_point_contribution_matrix.csv').open(encoding='utf-8-sig')))
evidence=json.loads((SRC/'plot_values.json').read_text('utf-8'))

NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
R='http://schemas.openxmlformats.org/package/2006/relationships';CT='http://schemas.openxmlformats.org/package/2006/content-types'
def tag(s):p,n=s.split(':');return '{'+NS[p]+'}'+n
def elem(s,**kw):return E.Element(tag(s),**{k:str(v) for k,v in kw.items()})
def dump(n):return E.tostring(n,encoding='utf-8',xml_declaration=True,standalone=True)
def mr(t,sty='i'):
    n=elem('m:r');rp=E.SubElement(n,tag('m:rPr'));E.SubElement(rp,tag('m:sty'),{tag('m:val'):sty})
    ar=E.SubElement(n,tag('a:rPr'),sz='3000',lang='en-US');E.SubElement(ar,tag('a:latin'),typeface='Cambria Math');E.SubElement(n,tag('m:t')).text=t;return n
def sub(b,s,plain=False):
    n=elem('m:sSub');E.SubElement(n,tag('m:e')).append(mr(b));E.SubElement(n,tag('m:sub')).append(mr(s,'p' if plain else 'i'));return n
def sup(b,s):
    n=elem('m:sSup');E.SubElement(n,tag('m:e')).append(mr(b,'p' if b=='10' else 'i'));E.SubElement(n,tag('m:sup')).append(mr(s,'p'));return n
def frac(num,den):
    n=elem('m:f');E.SubElement(n,tag('m:num')).extend(num);E.SubElement(n,tag('m:den')).extend(den);return n
def low(op,l):
    n=elem('m:limLow');E.SubElement(n,tag('m:e')).append(mr(op,'p'));E.SubElement(n,tag('m:lim')).extend(l);return n
eq={
 'theta_A':[sub('θ','A',True),mr(' = −177.5°','p')],
 'theta_B':[sub('θ','B',True),mr(' = −2.5°','p')],
 'stress':[mr('σ(θ,τ) = '),frac([sub('F','ax',True)],[sub('A','s',True)]),mr(' + '),frac([sub('M','1',True),mr('sin','p'),mr('θ − '),sub('M','2',True),mr('cos','p'),mr('θ')],[sub('Z','s',True)])],
 'damage':[sub('D','i'),mr(' = '),low('∑',[mr('k')]),sub('n','k'),sub('d','i,k')],
 'lambda':[sup('λ','*'),mr(' = 0.9999481909…','p')],
 'equal_part':[mr('(1−'),sup('λ','*'),mr(')'),sub('a','i')],
 'source_part':[sup('λ','*'),sub('b','i')],
 'norm_scale':[mr('×','p'),sup('10','−12')],
 'matrix_relation':[mr('max','p'),mr('('),sub('u','A',True),mr('+'),sub('v','A',True),mr(','),sub('u','B',True),mr('+'),sub('v','B',True),mr(') < '),mr('max','p'),mr('('),sub('u','i'),mr(')+'),mr('max','p'),mr('('),sub('v','i'),mr(')')],
 'Dg':[sub('D','g'),mr(' = '),low('max',[mr('i∈'),sub('I','g')]),mr(' ','p'),sub('D','i')],
 'Db':[sub('D','b',True),mr(' = '),mr('max','p'),mr('('),sub('D','m',True),mr(','),sub('D','s',True),mr(')')],
 'Dn':[sub('D','n',True),mr(' = '),low('max',[mr('g')]),mr(' ','p'),sub('D','g'),mr(' = '),sub('D','w',True)],
 'C':[mr('C = '),mr('ln','p'),frac([sub('D','b',True)],[sub('D','w',True)])],
 'damage_scale':[mr('×','p'),sup('10','−6')],
 'joint_scale':[sub('D','n',True),mr(' × '),sup('10','6')],
 'c_axis':[mr('C')],
 'dC':[mr('Δ','p'),mr('C'),mr(' = +0.8019','p')],
 'dDn':[frac([mr('Δ','p'),sub('D','n',True)],[sub('D','n,45°',True)]),mr(' = −16.9560%','p')],
 'correct_max':[sub('M','m',True),mr('('),sup('λ','*'),mr(') = 0.7398 × ','p'),sup('10','−12')],
}
with ZipFile(SRC/'chart_source.pptx') as z:parts={n:z.read(n) for n in z.namelist()}
slide=E.fromstring(parts['ppt/slides/slide1.xml']);tree=slide.find('p:cSld/p:spTree',NS)
chart_template=copy.deepcopy(next(n for n in tree if E.QName(n).localname=='graphicFrame'))
for n in list(tree):
    if E.QName(n).localname not in ['nvGrpSpPr','grpSpPr']:tree.remove(n)
with ZipFile(SRC/'methodology_math.pptx') as z:
    mathslide=E.fromstring(z.read('ppt/slides/slide1.xml'))
math_template=next(copy.deepcopy(n) for n in mathslide.find('p:cSld/p:spTree',NS) if n.find('.//m:oMath',NS) is not None)
for i,(name,terms) in enumerate(eq.items(),2001):
    shape=copy.deepcopy(math_template);nv=shape.find('.//p:cNvPr',NS);nv.set('name',name);nv.set('id',str(i))
    om=shape.find('.//m:oMath',NS)
    for n in list(om):om.remove(n)
    om.extend(terms);tree.append(shape)
for i,name in enumerate(['population_chart','decision_chart'],1):
    ch=copy.deepcopy(chart_template);nv=ch.find('.//p:cNvPr',NS);nv.set('name',name);nv.set('id',str(3000+i));ch.find('.//c:chart',NS).set(tag('r:id'),f'rIdFig3Chart{i}');tree.append(ch)
parts['ppt/slides/slide1.xml']=dump(slide)
rels=E.fromstring(parts['ppt/slides/_rels/slide1.xml.rels'])
for n in list(rels):
    if n.get('Type').endswith('/chart'):rels.remove(n)
for i in [1,2]:E.SubElement(rels,'{'+R+'}Relationship',Id=f'rIdFig3Chart{i}',Type=NS['r']+'/chart',Target=f'../charts/chart{i}.xml')
parts['ppt/slides/_rels/slide1.xml.rels']=dump(rels)

                                                                                            
helper=ast.parse((SRC/'native_chart_helpers.py').read_text('utf-8'))
module=ast.Module(body=[n for n in helper.body if isinstance(n,ast.FunctionDef) and n.name in ['chart','workbook']],type_ignores=[])
(SRC/'native_chart_helpers.py').write_text(ast.unparse(module)+'\n','utf-8')
exec(compile(module,'native_chart_helpers','exec'),globals())
chartbase=E.fromstring(parts['ppt/charts/chart1.xml'])
decision=[('45°',[float(spatial[0]['C_recomputed'])],[float(spatial[0]['D_n_x1e6'])]),('225°',[float(spatial[1]['C_recomputed'])],[float(spatial[1]['D_n_x1e6'])]),('Layout comparison',[float(r['C_recomputed']) for r in spatial],[float(r['D_n_x1e6']) for r in spatial])]
parts['ppt/charts/chart2.xml']=chart(chartbase,decision)
parts['ppt/embeddings/ChartData2.xlsx']=workbook(decision)

bar=E.fromstring(chart(chartbase,[('45°',[1,2,3],[float(spatial[0][k]) for k in ['D_m_x1e6','D_s_x1e6','D_w_x1e6']]),('225°',[1,2,3],[float(spatial[1][k]) for k in ['D_m_x1e6','D_s_x1e6','D_w_x1e6']])]))
sc=bar.find('.//c:scatterChart',NS);sc.tag=tag('c:barChart')
for n in list(sc):
    if E.QName(n).localname=='scatterStyle':sc.remove(n)
sc.insert(0,elem('c:barDir',val='col'));sc.insert(1,elem('c:grouping',val='clustered'))
for i,ser in enumerate(sc.findall('c:ser',NS)):
    for n in ser.findall('c:marker',NS)+ser.findall('c:smooth',NS):ser.remove(n)
    xv=ser.find('c:xVal',NS);xv.tag=tag('c:cat')
    for n in list(xv):xv.remove(n)
    sr=E.SubElement(xv,tag('c:strRef'));E.SubElement(sr,tag('c:f')).text='Data!$A$2:$A$4'
    cache=E.SubElement(sr,tag('c:strCache'));cache.append(elem('c:ptCount',val=3))
    for j,label in enumerate(['Main bolts','Side bolts','Welds']):pt=E.SubElement(cache,tag('c:pt'),idx=str(j));E.SubElement(pt,tag('c:v')).text=label
    yv=ser.find('c:yVal',NS);yv.tag=tag('c:val');yv.find('c:numRef/c:f',NS).text=f'Data!${chr(66+i)}$2:${chr(66+i)}$4'
axis=bar.find('.//c:valAx',NS);axis.tag=tag('c:catAx')
for n in list(axis):
    if E.QName(n).localname in ['majorUnit','minorUnit','crossBetween']:axis.remove(n)
for n in axis.findall('c:scaling/*',NS):
    if E.QName(n).localname in ['min','max','logBase']:n.getparent().remove(n)
parts['ppt/charts/chart1.xml']=dump(bar)
wb=Workbook();ws=wb.active;ws.title='Data';ws.append(['Population','45°','225°'])
for group,key in [('Main bolts','D_m_x1e6'),('Side bolts','D_s_x1e6'),('Welds','D_w_x1e6')]:ws.append([group,float(spatial[0][key]),float(spatial[1][key])])
buf=io.BytesIO();wb.save(buf);parts['ppt/embeddings/ChartData1.xlsx']=buf.getvalue()
for i in [1,2]:
    rel=E.Element('{'+R+'}Relationships',nsmap={None:R});E.SubElement(rel,'{'+R+'}Relationship',Id='rId1',Type=NS['r']+'/package',Target=f'../embeddings/ChartData{i}.xlsx');parts[f'ppt/charts/_rels/chart{i}.xml.rels']=dump(rel)
with ZipFile(SRC/'native_seed.pptx','w',ZIP_DEFLATED) as z:
    for n,v in parts.items():z.writestr(n,v)

items=[]
def text(n,t,x,y,w,h=36,size=29,color='17364C',bold=False,align=1):items.append(dict(kind='text',name=n,text=t,x=x,y=y,w=w,h=h,size=size,color=color,bold=bold,align=align))
def line(n,x,y,xx,yy,color='17364C',width=2.5,arrow=False,dash=False):items.append(dict(kind='line',name=n,x=x,y=y,x2=xx,y2=yy,color=color,width=width,arrow=arrow,dash=dash))
def shape(n,x,y,w,h,fill='FFFFFF',stroke='9DADB7',typ=1,width=1.6):items.append(dict(kind='shape',name=n,x=x,y=y,w=w,h=h,fill=fill,stroke=stroke,type=typ,width=width))
def poly(n,pts,color='0063B8',width=3,dash=False):items.append(dict(kind='polyline',name=n,points=pts,color=color,width=width,dash=dash))
def native(n,x,y,w,h=55,size=30):items.append(dict(kind='native',name=n,x=x,y=y,w=w,h=h,size=max(size,32)))
for letter,x,y in [('a',24,18),('b',790,18),('c',24,550),('d',790,550)]:text('panel_'+letter,'('+letter+')',x,y,65,45,36,bold=True)
                                                                                         
for label,cx,angle,color,ident in [('A',230,-177.5,'0063B8','Main bolt 03 · element 30'),('B',575,-2.5,'008776','Main bolt 16 · element 160')]:
    cy=158;r=75
    shape('fiber_'+label+'_circle',cx-r,cy-r,2*r,2*r,'F6F9FB',color,9,3)
    line('fiber_'+label+'_e1',cx-91,cy,cx+102,cy,'9DADB7',1.8,True)
    line('fiber_'+label+'_e2',cx,cy+88,cx,cy-100,'9DADB7',1.8,True)
    xx=cx+r*math.cos(math.radians(angle));yy=cy-r*math.sin(math.radians(angle))
    line('fiber_'+label+'_radius',cx,cy,xx,yy,color,3)
    shape('fiber_'+label+'_point',xx-7,yy-7,14,14,color,color,9,0)
    text('fiber_'+label+'_identity',ident,cx-155,262,310,35,27,color,align=2)
    text('fiber_'+label+'_name','Point '+label,cx-80,35,160,35,30,color,True,2)
    native('theta_'+label,cx-125,302,250,44,28)
    text('fiber_'+label+'_e1label','1',cx+105,cy-15,35,30,26,'617889')
    text('fiber_'+label+'_e2label','2',cx+13,cy-73,35,30,26,'617889')
native('stress',66,353,650,76,30)
text('same_point','Same section and fiber through every excursion',63,444,658,35,28,align=2)
text('signed_stress','Signed stress',67,490,174,35,28)
line('rainflow_arrow',250,507,282,507,'17364C',2.5,True)
text('rainflow','rainflow',293,490,127,35,28)
native('damage',435,477,280,55,30)

                                                                                           
text('case_b','Main bolts · W3 · preload ratio 0.30 · descending',790,66,690,36,27)
native('lambda',885,108,480,46,28)
native('equal_part',904,160,180,46,28);native('source_part',1118,160,160,46,28)
text('sum_label','Row sum',1324,171,150,36,27,align=2)
native('norm_scale',800,168,100,38,25)
for j,row in enumerate(matrix):
    y=222+j*91;col='0063B8' if j==0 else '008776'
    text('row_'+str(j),'Point '+row['point'],791,y+21,120,42,29,col,True)
    for k,key in enumerate(['equal_part_x1e12','source_part_x1e12']):
        highlight=(j,k) in [(0,0),(1,1)]
        shape(f'cell_{j}_{k}',915+207*k,y,177,70,'FFF1CC' if highlight else 'F0F5F8','E6A500' if highlight else 'C3D0D7',1,2 if highlight else 1)
        text(f'cell_value_{j}_{k}',f'{float(row[key]):.4f}',920+207*k,y+16,167,42,32,col,False,2)
    line('sumarrow_'+str(j),1305,y+36,1342,y+36,'17364C',2.4,True)
    text('rowsum_'+str(j),f'{float(row["total_x1e12"]):.4f}',1349,y+16,130,42,32,'17364C',True,2)
line('take_col1a',1094,257,1108,257,'C18400',2.5)
line('take_col1b',1108,257,1108,406,'C18400',2.5)
line('take_col1c',1108,406,1003,406,'C18400',2.5)
line('take_col1d',1003,406,1003,418,'C18400',2.5,True)
line('take_col2',1210,386,1210,418,'C18400',2.5,True)
text('colmax1','0.6014',927,423,154,40,29,'996800',align=2)
text('plus','+',1092,423,43,40,30,'996800',align=2)
text('colmax2','0.5064',1134,423,154,40,29,'996800',align=2)
text('stitch_total','= 1.1078',1295,423,185,40,32,'996800',True,2)
text('comparison_b','Different-point endpoint maxima',813,473,455,36,28,'996800')
text('error_b','+49.7400%',1270,473,210,40,32,'996800',True,2)
text('row_max_label','Max. row sum',813,514,200,34,27,'0063B8')
line('row_max_arrow',1019,532,1052,532,'0063B8',2.5,True)
native('correct_max',1065,507,420,44,32)
                                                                                    
eq_unused='matrix_relation'

text('case_c','Matched 45° / 225° layouts · EC3 · DNV sector',63,594,658,35,27)
native('Dg',72,636,420,57,30);native('damage_scale',576,643,110,40,26)
text('legend45','45°',505,684,75,35,27)
shape('legend45_box',472,692,22,18,'E4EBF1','617889',1,2)
text('legend225','225°',624,684,90,35,27)
shape('legend225_box',591,692,22,18,'617889','617889',1,0)
native('Db',76,958,410,55,30)
text('selection_side','Side',475,972,80,36,29,'617889',True,2)
line('selection_arrow',565,991,610,991,'0063B8',2.8,True)
text('selection_main','Main',624,972,90,36,29,'0063B8',True,2)
text('selection_angles','45°             225°',460,1010,247,32,26,'617889',False,2)

native('C',840,593,300,65,32)
native('Dn',1160,591,330,63,32)
native('joint_scale',786,659,170,40,26)
native('c_axis',1445,943,40,40,29)
text('weld_domain','Weld governs both layouts',1026,694,380,36,27,'008776')
native('dC',836,993,300,47,32)
native('dDn',1168,974,315,65,28)
text('condition_arrow','45°',872,741,80,35,27,'617889')
text('condition_arrow2','225°',1232,874,94,35,27,'0063B8')
notes='''Figure 3 explains fixed-material-point accumulation and hierarchical selection through two distinct examples from the manuscript.
Panel (a) shows local cross-section material directions of the two active main-bolt points in the normalized W3 exposure example. They are not circumferential bolt-layout azimuths. Source point identifiers are main_03 / LS2-1 / element 30 / IP1 / -177.5 degrees and main_16 / LS2-1 / element 160 / IP1 / -2.5 degrees. The section drawing is schematic.
Panel (b) evaluates the two points at the exact exposure-envelope intersection, using rational coefficients from the complete 34560-point population. The columns are normalized equal-bin and source-count contributions, not temporal increments. Rounded values are displayed, while all calculations use the retained precision. Amber boxes select different material points. The exact intersection and four contributions are supplied in the source CSV files.
Panels (c,d) use the separate prescribed finite-block EC3 and DNV-sector comparison for the matched 45-degree and 225-degree spatial layouts. Their nominal command means and histograms are equal. The arrow compares configurations, not a chronological degradation process. The all-bolt controller changes from side bolts to main bolts, while the whole-joint controller remains the weld population.
Scientific sources are the fixed-point accumulation records, spatial population comparison and exposure-envelope coefficients supplied with the article. Details are in the source data and the accompanying source index. No new finite-element response was generated for this figure.'''
layout={'width':1500,'height':1061,'objects':items,'notes':notes,'unused_equation':eq_unused}
(SRC/'figure3_layout.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2),'utf-8')
caption='''Fig. 3. Material-point retention, population selection and fatigue decisions. (a) Fixed main-bolt fibers A and B at integration point 1. The local fiber angle θ is retained through the ordered history τ. Synchronous axial force F_ax and bending moments M_1 and M_2 define stress using section area A_s and modulus Z_s. (b) Weighted contributions at λ* = 0.9999481909… for preload ratio 0.30, descending mapping and W3 resistance. The coefficients a_i and b_i are equal-bin and source-count endpoint damage per normalized exposure. Values use 10⁻¹² units. The two points tie on the complete 34,560-point upper envelope. Mixing endpoint maxima from different points gives 1.1078 rather than the same-point maximum 0.7398, a 49.7400% overestimate. (c) Population damage for the separate finite-block comparison of matched 45° and 225° preload layouts, using EC3 bolts and DNV sector-search welds. Pale and solid bars distinguish layouts. (d) The same pair in competition–severity coordinates. The all-bolt controller changes from side bolts to main bolts, while welds govern the joint in both layouts. C increases by 0.8019 and Dₙ decreases by 16.9560%. The arrow compares configurations.'''
(OUT/'Figure_3_Caption.txt').write_text(caption+'\n','utf-8')
(SRC/'plot_values.json').write_text(json.dumps({'matrix':evidence['matrix'],'spatial':evidence['spatial']},indent=2),'utf-8')
print(json.dumps({'out':str(OUT),'objects':len(items),'caption_words':len(caption.split())}))
