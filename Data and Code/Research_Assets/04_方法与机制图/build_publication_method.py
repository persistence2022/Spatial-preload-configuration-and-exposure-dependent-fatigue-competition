from pathlib import Path
import json,csv,math,hashlib,shutil
R=Path(__file__).resolve().parent.parent;P=R/'04_方法与机制图';A=R/'Reconstruction_Support/visual_reconstruction';A.mkdir(exist_ok=True,parents=True)
W=183/25.4*72;H=402;MAIN='0059A3';SIDE='616E75';WELD='05755C';CONTACT='D15714';INK='253647';GRAY='667780';PALE='E2E8ED';items=[]
def obj(kind,name,**kw):items.append(dict(kind=kind,name=name,**kw))
def txt(name,s,x,y,w,h=13,bold=False,color=INK,size=8,italic=False,align=1):obj('text',name,text=s,x=x,y=y,w=w,h=h,size=size,bold=bold,color=color,italic=italic,align=align)
def line(name,x,y,x2,y2,c=GRAY,width=.85,arrow=False,dash=False):obj('line',name,x=x,y=y,x2=x2,y2=y2,color=c,width=width,arrow=arrow,dash=dash)
def dot(name,x,y,r=1.75,c=MAIN,open=False):obj('ellipse',name,x=x-r,y=y-r,w=r*2,h=r*2,fill='FFFFFF' if open else c,stroke=c,weight=.65)
def rect(name,x,y,w,h,c,stroke='FFFFFF',weight=.65):obj('box',name,x=x,y=y,w=w,h=h,fill=c,stroke=stroke,weight=weight,round=False)
def panel(name,title,x,y,w):txt('panel_'+name,'('+name+')',x,y,16,13,True,size=9);txt('panelname_'+name,title,x+19,y+.6,w-19,13,True,size=8)
def eq(name,tex,x,y,w,h=18):obj('math',name,tex=tex,text=tex,x=x,y=y,w=w,h=h,size=8,color=INK,bold=False,align=1)
                                                                                    
panel('a','Engineering object and preload field',10,9,223)
obj('native_group','actual_tower',source='整塔和节点矢量图.pptx',group=1,x=16,y=28,h=151)
obj('native_group','actual_KK_joint',source='整塔和节点矢量图.pptx',group=2,x=85,y=31,h=144)
                                                                                  
line('tower_zoom_1',59,154,82,104,GRAY,.65,dash=True);line('tower_zoom_2',59,163,82,118,GRAY,.65,dash=True)
                                                                              
line('flange_label',136,105,176,84,MAIN,.85);txt('main_label','Main bolts',178,76,53,12,color=MAIN)
line('side_label',117,84,174,55,SIDE,.85);txt('side_text','Side bolts',176,47,55,12,color=SIDE)
line('weld_label',123,132,176,150,WELD,.85);txt('weld_text','Weld toes',178,145,49,12,color=WELD)
for j,(r,c) in enumerate([(1,SIDE),(.6,CONTACT),(.3,MAIN)]):
 rect('rbar'+str(j),87,181+j*8,75*r,3,c);txt('rtext'+str(j),str(r),169,177+j*8,26,11,size=8)
txt('rlabel','Nominal main-bolt ratio',86,206,137)
txt('sideheld','72 side-bolt installation commands unchanged',15,224,215,22,size=8)
                                                                              
panel('b','Archived exposure and controlled comparisons',250,9,255)
rows=list(csv.DictReader((R/'02_分析代码与数据/data/spectrum_distance_weights.csv').open(encoding='utf8')))
x0=274;y0=116;pw=220;ph=69
line('wx',x0,y0,x0+pw,y0,width=.65);line('wy',x0,y0,x0,y0-ph,width=.65)
prev=(x0,y0)
for i,q in enumerate(rows):
 pt=(x0+float(q['bin_fraction'])*pw,y0-float(q['source_cumulative'])*ph)
 line('weight_curve_'+str(i),*prev,*pt,MAIN,1.25);prev=pt
line('equal_exposure',x0,y0,x0+pw,y0-ph,WELD,.85,dash=True)
for v in [0,.5,1]:
 txt('wxtick'+str(v),str(v),x0+pw*v-7,y0+3,22,11,size=8)
 txt('wytick'+str(v),str(v),x0-21,y0-ph*v-5,18,11,size=8)
txt('wxname','Ranked bin fraction',x0+55,y0+17,135,12)
txt('wyname','Cumulative exposure weight',x0-5,27,193,12)
line('countkey',279,145,295,145,MAIN,1.25);txt('countlabel','Source counts',300,139,83)
line('equalkey',394,145,410,145,WELD,.85,dash=True);txt('equallabel','Equal bins',415,139,80)
eq('weight_equation',r'\boldsymbol{w}(\lambda)=(1-\lambda)\boldsymbol{w}_{\mathrm{eq}}+\lambda\boldsymbol{w}_{\mathrm{src}}',263,164,242,22)
txt('count_number','1516 populated bins',266,192,125,13,bold=True,color=MAIN)
txt('controlled','Matched geometry, loading branch\nand fatigue-resistance definition',266,210,237,27)
                                                                                      
line('down_flow',252,242,252,256,INK,1.25,True)
line('separator',10,251,508,251,PALE,.65)
panel('c','Accumulate at fixed material points',10,261,266)
obj('ellipse','fixed_section',x=15,y=287,w=42,h=42,fill='FFFFFF',stroke=MAIN,weight=.85)
line('section_rad',36,308,52,298,MAIN,.65);dot('material_point',52,298,2,MAIN)
txt('fixedpoint','p',55,291,12,13,italic=True)
txt('sectionlabel','Fixed section\nand direction',10,334,76,22,size=8)
eq('stress_route',r'\sigma_p(t)\;\longrightarrow\;\Delta\sigma_{pk},\ n_k',77,284,198,24)
eq('point_damage',r'D_p=\sum_k\frac{n_k}{N_{pk}}',89,315,169,29)
line('point_to_group',268,314,290,314,INK,1.25,True)
                                                                          
panel('d','Select control and retain severity',298,261,209)
for i,(lab,c) in enumerate([('Main bolts',MAIN),('Side bolts',SIDE),('Welds',WELD)]):
 x=300+i*69;rect('group_band_'+str(i),x,284,61,2.4,c);txt('group_label_'+str(i),lab,x,291,68,12,color=c)
eq('group_envelope',r'D_g=\max_{p\in\mathcal{P}_g}D_p',315,307,180,18)
eq('competition',r'C=\ln\frac{\max(D_{\mathrm{m}},D_{\mathrm{s}})}{D_{\mathrm{w}}}',300,330,128,27)
eq('severity',r'D_{\mathrm{n}}=\max_gD_g',432,332,77,23)
line('validation_separator',10,365,508,365,PALE,.65)
panel('e','Independent numerical checks',10,374,156)
txt('check_sources','Source identities',179,375,100,12)
line('check_1',262,381,280,381,GRAY,.85,True)
txt('check_decode','Independent decoding',285,375,108,12)
line('check_2',389,381,403,381,GRAY,.85,True)
txt('check_compare','Matched sensitivity',408,375,101,12)
fig=dict(id='Figure01_Method',width=W,height=H,objects=items,caption=r'Figure 1. Engineering geometry, exposure representation and the analysis hierarchy for fatigue competition. (a) The lattice wind-turbine tower and the bolted–welded KK joint, with the main-bolt, side-bolt and weld populations identified. The three nominal main-bolt preload ratios are evaluated in separately assembled states while the 72 side-bolt installation commands remain unchanged. The drawing enlargement preserves the original geometry and is not a finite-element result field. (b) Actual cumulative normalized counts over all 1516 populated spectrum bins, ranked by decreasing count, compared with equal-bin weights. The mixture parameter $\lambda$ interpolates between these two weight vectors while the model, response branch and fatigue definition remain matched. Bin order in this plot is a rank coordinate, not chronological service time. (c) Stress histories and counted ranges are evaluated at a fixed material point and direction. The accumulated point damage is formed before any population maximum is selected. (d) Separate main-bolt, side-bolt and weld envelopes feed the bolt–weld log ratio $C$ and the whole-joint damage envelope $D_{\mathrm{n}}$. The diagram separates control identity from severity. (e) Source-identity checks, independent numerical decoding and matched sensitivity analyses check the applicable inputs and operations. It does not represent a measured chronological fracture sequence.',purpose='Connect actual engineering geometry, measured archive weights, pointwise fatigue operators and distinct control/severity outputs.',hypotheses='H1 H2')
(P/'publication_layouts.json').write_text(json.dumps([fig],ensure_ascii=False,indent=2),'utf8')
(A/'method_geometry_and_exposure_binding.json').write_text(json.dumps(dict(sources=[dict(path='04_方法与机制图/assets/source_tower_and_joint.pptx',sha256=hashlib.sha256((P/'assets/source_tower_and_joint.pptx').read_bytes()).hexdigest()),dict(path='02_分析代码与数据/data/spectrum_distance_weights.csv',sha256=hashlib.sha256((R/'02_分析代码与数据/data/spectrum_distance_weights.csv').read_bytes()).hexdigest())],count_points=len(rows),original_native_groups=2,physical_width_mm=183),ensure_ascii=False,indent=2),'utf8')
print('Generated method layout',len(items),'objects')
