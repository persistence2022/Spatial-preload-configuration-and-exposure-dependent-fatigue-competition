from pathlib import Path
import json,math
P=Path(__file__).resolve().parent
W=183/25.4*72;MAIN='0059A3';SIDE='616E75';WELD='05755C';CONTACT='D15714';INK='253647';GRAY='667780';PALE='E2E8ED'
items=[]
def obj(kind,name,**kw):items.append(dict(kind=kind,name=name,**kw))
def txt(name,s,x,y,w,h=13,bold=False,color=INK,size=8,italic=False):obj('text',name,text=s,x=x,y=y,w=w,h=h,size=size,bold=bold,color=color,italic=italic,align=1)
def line(name,x,y,x2,y2,c=GRAY,width=.85,arrow=False,dash=False):obj('line',name,x=x,y=y,x2=x2,y2=y2,color=c,width=width,arrow=arrow,dash=dash)
def dot(name,x,y,r=1.75,c=MAIN):obj('ellipse',name,x=x-r,y=y-r,w=r*2,h=r*2,fill=c,stroke=c,weight=.65)
def rect(name,x,y,w,h,c,stroke='FFFFFF',weight=.65):obj('box',name,x=x,y=y,w=w,h=h,fill=c,stroke=stroke,weight=weight,round=False)
def panel(name,x,y):txt('panel_'+name,'('+name+')',x,y,16,13,True,size=9)
def eq(name,tex,x,y,w,h=18):obj('math',name,tex=tex,text=tex,x=x,y=y,w=w,h=h,size=8,color=INK,bold=False,align=1)
figs=json.loads((P/'publication_layouts.json').read_text('utf8'))
                                                                                  
panel('a',10,9)
obj('native_group','actual_joint',source='source_tower_and_joint.pptx',group=2,x=38,y=38,h=218)
line('applied_a',73,34,91,64,INK,1.25,True);line('applied_b',177,34,160,64,INK,1.25,True)
eq('load_symbol',r'\boldsymbol{F}(t),\ \boldsymbol{M}(t)',83,16,95,18)
line('main_population',115,145,190,129,MAIN,.85);txt('main_text','Main bolts',173,114,65,color=MAIN)
line('side_population',93,116,18,89,SIDE,.85);txt('side_text','Side bolts',15,73,67,color=SIDE)
line('weld_population',95,188,189,213,WELD,.85);txt('weld_text','Weld toes',175,216,62,color=WELD)
                                                                                                                
line('contact_location',100,152,25,180,CONTACT,.85);txt('contact_text','Interface support',11,185,89,color=CONTACT)
line('contact_quantity',100,155,81,165,CONTACT,1.25,True)
txt('joint_condition','Matched prescribed preload states',18,269,208)
line('geometry_to_response',221,144,246,144,INK,1.25,True)
                                                                     
panel('b',252,9)
obj('ellipse','bolt_section',x=267,y=38,w=54,h=54,fill='FFFFFF',stroke=MAIN,weight=.85)
line('material_radius',294,65,312,45,MAIN,.65);dot('material_point',312,45,2,MAIN);txt('point_label','p',317,37,12,13,italic=True)
line('axis_y',294,65,326,65,GRAY,.65,True);line('axis_z',294,65,294,30,GRAY,.65,True)
txt('ax_y','y',327,60,11,13,italic=True);txt('ax_z','z',287,24,11,13,italic=True)
txt('fixed_bolt','Fixed bolt fibre',337,38,127,color=MAIN)
eq('synchronous_stress',r'\sigma_p(t)=\sigma_{\mathrm{N},p}(t)+\sigma_{\mathrm{B},p}(t)',331,57,180,27)
                                                           
line('plate',268,135,320,135,WELD,.85);line('weld_surface',278,115,300,135,WELD,1.25);line('wall',278,108,278,115,WELD,.85)
dot('toe',300,135,2,WELD);line('toe_normal',300,135,317,113,WELD,.85,True);txt('toe_p','p',303,137,12,13,italic=True)
txt('registered_weld','Registered weld toe',337,108,164,color=WELD)
eq('hotspot_stress',r'\sigma_{\mathrm{hs},p}(t)',350,127,115,19)
txt('direction_basis','Location and stress measure retained',267,158,242)
line('mechanics_assessment',383,177,383,194,INK,1.25,True)
                                                                                  
panel('c',252,204)
for i,(lab,w) in enumerate([('Stress ranges',77),('S–N definition',82),('Exposure',67)]):
 x=267+i*82;txt('assessment_'+str(i),lab,x,211,w);line('assessstem_'+str(i),x+32,229,x+32,243,GRAY,.85,True)
eq('conditional_damage',r'D_p=\sum_k\frac{n_k}{N_{pk}}',322,244,131,29)
txt('conditional_scope','Pointwise accumulation before group selection',261,281,248)
cap='Mechanical coupling and the distinct role of fatigue-assessment choices. (a) The joint geometry locates the main-bolt, side-bolt and weld populations in the bolted–welded KK joint. Applied force and moment arrows and the interface-support marker are qualitative annotations. They do not depict measured force magnitudes or a predicted relaxation history. Matched prescribed preload states are compared through their spatial contact support and signed load transfer. (b) Synchronous axial and bending stresses are combined at the same fixed bolt fibre. Weld stresses retain the registered toe location and the adopted stress definition. The bolt section and local toe profile are schematic views that identify the evaluation location. (c) Compatible stress ranges, fatigue resistance and exposure counts determine cumulative damage at each point before group selection. Mechanical response redistribution and a change caused by assessment choices are therefore distinct explanations that require matched comparisons. No temporal damage-feedback loop or chronological fracture sequence is implied.'
figs=[f for f in figs if f['id']!='Figure03_MechanicalInterpretation'];figs.append(dict(id='Figure03_MechanicalInterpretation',width=W,height=308,objects=items,caption=cap,purpose='Integrate actual joint topology and synchronous fixed-location mechanics while separating assessment-induced changes.',replaces=['Fig. 3','Mechanism04_MechanicsAndAssessment']))
                                                                  
items=[];panel('a',10,9)

txt('hist_condition','Fixed material point and direction',34,27,198)
line('haxisx',35,93,215,93,GRAY,.65);line('haxisy',35,93,35,51,GRAY,.65)
                                                                        
vals=[0,.7,-.4,.9,-.65,.2,.8,-.3,0]
for j,(v,z) in enumerate(zip(vals,vals[1:])):line('trace_'+str(j),38+j*21,72-v*18,38+(j+1)*21,72-z*18,MAIN,1.25)
txt('history_axis','Ordered sample',100,99,91)
line('history_to_count',132,115,132,131,INK,1.25,True);txt('rainflow','Rainflow ranges and counts',68,139,180)
eq('cycles',r'\{\Delta\sigma_{pk},\ n_{pk}\}',81,155,150,21)
panel('b',271,9)

                                                                              
for i in range(4):
 for j in range(3):rect('spectrum_cell_'+str(i)+'_'+str(j),297+i*21,42+j*14,18,11,'FFFFFF',GRAY,.65)
txt('range_label','Range',297,89,65);txt('mean_label','Mean',386,55,65)
line('spectrum_to_branch',403,67,426,67,INK,1.25,True)
txt('branch_label','Adopted\nresponse\nbranch',435,47,75,38)
line('branch_to_count',454,93,454,131,INK,1.25,True)
eq('weights',r'\{\Delta\sigma_{pk},\ n_k\}',355,151,151,26)
txt('archive_condition','Fixed material point and mapping',293,119,211)
                                                                                   
line('finite_to_acc',132,181,132,194,INK,.85);line('finite_horizontal',132,194,259,194,INK,.85)
line('archive_to_acc',422,181,422,194,INK,.85);line('archive_horizontal',422,194,259,194,INK,.85)
line('common_to_point',259,194,259,210,INK,1.25,True)
panel('c',10,216);eq('damage_sum',r'D_p=\sum_k\frac{n_k}{N_{pk}}',45,218,131,29)
txt('accum_first','Accumulate at each point',33,251,148)
line('accum_to_pop',186,237,209,237,INK,1.25,True)
for i,(g,c) in enumerate([('m',MAIN),('s',SIDE),('w',WELD)]):
 y=216+i*25;rect('group_line_'+g,222,y+7,4,8,c);eq('group_eq_'+g,r'D_{\mathrm{'+g+r'}}=\max_{p\in\mathcal{P}_{\mathrm{'+g+r'}}}D_p',232,y,131,22)
line('pop_to_joint',374,246,397,246,INK,1.25,True)
eq('joint_damage',r'D_{\mathrm{n}}=\max_gD_g',404,216,107,22)
eq('control_id',r'g^*=\underset{g}{\operatorname{arg\,max}}D_g',400,245,111,25)
line('section_divider',10,300,509,300,PALE,.65)
panel('d',10,313)
eq('control_ratio',r'C=\ln\frac{\max(D_{\mathrm{m}},D_{\mathrm{s}})}{D_{\mathrm{w}}}',35,312,146,28)
txt('control_ratio_note','Control identity',58,346,106)
eq('severity_output',r'D_{\mathrm{n}}',235,319,50,24)
txt('severity_note','Whole-joint severity',208,346,138)
eq('noncommuting',r'\max_p\sum_k d_{pk}\le\sum_k\max_p d_{pk}',332,314,180,30)
txt('order_note','Select after accumulation',339,346,173)
cap=r'Fixed-point accumulation, hierarchical selection and distinct decision outputs. (a) An illustrative finite ordered stress trace is counted at one fixed material point and direction to obtain its ranges and cycle counts. (b) Archived mean–range counts instead use the adopted response mapping at the same fixed location. The uncoloured spectrum grid denotes the bin domain and is not a measured occupancy map. These are distinct input representations. (c) Both routes accumulate damage at each material point before maxima are selected within the main-bolt, side-bolt and weld populations, denoted by upright subscripts m, s and w. The largest group value defines the whole-joint envelope and its maximizing group. (d) The bolt–weld log ratio $C$ characterizes relative control, while $D_{\mathrm{n}}$ retains joint severity. The displayed upper bound follows from maximizing each nonnegative cycle contribution independently. It becomes strict when no one fixed point attains every contributing cycle maximum. Equality remains possible. The schematic expresses the implemented evaluation order and does not establish a chronological fracture sequence.'
figs=[f for f in figs if f['id']!='Mechanism02_Selection'];figs.append(dict(id='Mechanism02_Selection',width=W,height=367,objects=items,caption=cap,purpose='Merge fixed-point finite-history and archived-spectrum routes with population and joint selection.',replaces=['Scheme S1','Mechanism02_Selection']))
(P/'publication_layouts.json').write_text(json.dumps(figs,ensure_ascii=False,indent=2),'utf8')
print('Built',len(figs),'publication layouts')
