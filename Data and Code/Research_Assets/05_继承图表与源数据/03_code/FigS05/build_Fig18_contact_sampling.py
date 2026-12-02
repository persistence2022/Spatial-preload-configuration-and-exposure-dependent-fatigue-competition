import os
"""Native vector contact-sampling figure from sealed, independently checked CSVs.

No solver, ODB or MATLAB. Dimensions are the final print dimensions.
"""
import csv,datetime,hashlib,json,math,pathlib,os,sys
os.environ.setdefault('MPLCONFIGDIR',str(pathlib.Path(__file__).resolve().parents[2]/'06_审查记录'/'contact_sampling'/'Fig18_visual_QA'/'matplotlib_cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D

OUT=pathlib.Path(__file__).resolve().parent
S3=OUT.parents[1]
SRC=S3/'04_结果'/'increment_reference_contact'/'contact_sampling_comparison.json'
QA=S3/'06_审查记录'/'contact_sampling'/'Fig18_visual_QA'
STEM='Fig18_contact_path_sampling'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def bind(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def table(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
r=load(SRC)
for item in r['sources']+[r['diagnostic_csv'],r['code']]:
    p=pathlib.Path(item['path']);assert p.stat().st_size==item['bytes']and sha(p)==item['sha256']
pressure='max_pressure_MPa';area='opening_and_pressure_free_area_fraction_g1e-4mm_p1e-3MPa'
diagnostics=table(pathlib.Path(r['diagnostic_csv']['path']))
maps={m:{(x['step'],int(x['frame'])):x for x in diagnostics if x['metric']==m}for m in(pressure,area)}
assert len(maps[pressure])==len(maps[area])==347
order=list(maps[pressure]);data=[];travel=0.;previous_q=5.
metric_records={x['metric']:x for x in r['metrics']}
coarse={m:{x['step']:x['coarse_value']for x in metric_records[m]['paired_endpoints']}for m in(pressure,area)}
for i,key in enumerate(order):
    a=maps[pressure][key];b=maps[area][key];q=float(a['q']);travel+=abs(q-previous_q);previous_q=q
    last=(i==len(order)-1 or order[i+1][0]!=key[0])
    data.append(dict(step=key[0],frame=key[1],native_increment=int(a['native_increment']),q=q,load_travel=travel,endpoint=last,pressure_MPa=float(a['native_value']),pressure_chord_MPa=float(a['same_solution_endpoint_interpolation']),joint_open_area_percent=100*float(b['native_value']),joint_open_area_chord_percent=100*float(b['same_solution_endpoint_interpolation']),coarse_pressure_MPa=coarse[pressure][key[0]]if last else None,coarse_joint_open_area_percent=100*coarse[area][key[0]]if last else None))
assert len([x for x in data if x['endpoint']])==21
assert data[0]['load_travel']==0 and math.isclose(data[-1]['load_travel'],20,abs_tol=1e-12)
assert min(x['q']for x in data)==-5 and data[0]['q']==data[-1]['q']==5
for name in('times.ttf','timesbd.ttf','timesi.ttf','timesbi.ttf'):font_manager.fontManager.addfont(os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts')+'/'+name)
assert pathlib.Path(font_manager.findfont('Times New Roman')).name.lower()=='times.ttf'
plt.rcParams.update({'font.family':'Times New Roman','font.size':8.5,'axes.titlesize':9.5,'axes.labelsize':8.5,'xtick.labelsize':8.0,'ytick.labelsize':8.0,'legend.fontsize':8.0,'axes.linewidth':.65,'lines.linewidth':1.05,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','axes.unicode_minus':True,'savefig.facecolor':'white','figure.facecolor':'white'})
plt.rcParams.update({'mathtext.fontset':'custom','mathtext.rm':'Times New Roman','mathtext.it':'Times New Roman:italic','mathtext.bf':'Times New Roman:bold','mathtext.sf':'Times New Roman','mathtext.tt':'Times New Roman','mathtext.cal':'Times New Roman:italic','mathtext.fallback':None})
fig,axes=plt.subplots(2,2,figsize=(180/25.4,159/25.4))
fig.subplots_adjust(left=.095,right=.978,bottom=.085,top=.885,wspace=.30,hspace=.55)
blue='#255F8B';orange='#BE6B19';black='#202020';gray='#53616B'
for ax in axes.flat:
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(direction='out',length=3,width=.6,pad=2.5)
    ax.grid(axis='y',color='#DEE3E6',linewidth=.45,zorder=0)
def plot_rows(ax,rows,xkey,ykey,chordkey,coarsekey,markers=False):
    x=[v[xkey]for v in rows]
    ax.plot(x,[v[chordkey]for v in rows],color=orange,linestyle=(0,(4,2.5)),linewidth=1.05,zorder=2)
    ax.plot(x,[v[ykey]for v in rows],color=blue,linewidth=1.15,marker='o'if markers else None,markersize=2.1,markeredgewidth=0,zorder=3)
    ends=[v for v in rows if v['endpoint']]
    ax.plot([v[xkey]for v in ends],[v[coarsekey]for v in ends],linestyle='none',marker='s',markersize=3.5,markerfacecolor='none',markeredgecolor=black,markeredgewidth=.7,zorder=4)
legend=[Line2D([0],[0],color=blue,lw=1.15,label='Native automatic-control frames'),Line2D([0],[0],color=orange,lw=1.05,ls=(0,(4,2.5)),label='Same-solution endpoint chord'),Line2D([0],[0],color=black,ls='none',marker='s',ms=3.5,mfc='none',mew=.7,label='Coarse-setting endpoints')]
fig.legend(handles=legend,loc='upper center',bbox_to_anchor=(.53,.978),ncol=3,frameon=False,handlelength=2.3,columnspacing=1.45,handletextpad=.6)
for ax,y,ch,co in[(axes[0,0],'pressure_MPa','pressure_chord_MPa','coarse_pressure_MPa'),(axes[0,1],'joint_open_area_percent','joint_open_area_chord_percent','coarse_joint_open_area_percent')]:
    plot_rows(ax,data,'load_travel',y,ch,co)
    ax.set_xlim(-.4,20.4)
    ax.set_xticks([0,5,10,15,20],['0\n'+r'$q=+5$','5','10\n'+r'$q=-5$','15','20\n'+r'$q=+5$'])
    ax.set_xlabel(r'Cumulative load travel, $\mathrm{\Sigma}|\mathrm{\Delta}q|$',labelpad=5)
axes[0,0].set(title='(a) Maximum contact pressure',ylabel='Maximum pressure (MPa)',ylim=(28,96))
axes[0,1].set(title='(b) Joint opening-area fraction',ylabel='Joint opening area (%)',ylim=(-3,74))
axes[0,0].text(.035,.97,'Endpoint setting difference\n'+r'$\max\,|\mathrm{\Delta}p|=0.0212$ MPa',transform=axes[0,0].transAxes,ha='left',va='top',fontsize=8,color=gray)
axes[0,1].text(.50,.84,'All 21 endpoint area\nvalues agree',transform=axes[0,1].transAxes,ha='center',va='top',fontsize=8,color=gray)
pressure_zoom=[v for v in data if v['step']in('CL006_P04','CL007_P03')and 1-1e-12<=v['load_travel']<=2+1e-12]
area_zoom=[v for v in data if 0<=v['load_travel']<=1+1e-12]
plot_rows(axes[1,0],pressure_zoom,'q','pressure_MPa','pressure_chord_MPa','coarse_pressure_MPa',True)
plot_rows(axes[1,1],area_zoom,'q','joint_open_area_percent','joint_open_area_chord_percent','coarse_joint_open_area_percent',True)
axes[1,0].set(title=r'(c) Pressure along $q=+4$ to $+3$',xlabel=r'$q$, descending branch',ylabel='Maximum pressure (MPa)',xlim=(4.04,2.96),ylim=(31.5,45.5))
axes[1,1].set(title=r'(d) Opening along $q=+5$ to $+4$',xlabel=r'$q$, descending branch',ylabel='Joint opening area (%)',xlim=(5.04,3.96),ylim=(47,70))
axes[1,0].set_xticks([4,3.75,3.5,3.25,3]);axes[1,1].set_xticks([5,4.75,4.5,4.25,4])
for ax,metric,scale,text in[(axes[1,0],pressure,1,'Native − chord\n−6.950 MPa'),(axes[1,1],area,100,'Native − chord\n+3.587 percentage points')]:
    point=metric_records[metric]['largest_interpolation_deviation'];q=point['q'];yn=scale*point['native_value'];yi=scale*point['same_solution_endpoint_interpolation']
    ax.annotate('',xy=(q,yn),xytext=(q,yi),arrowprops=dict(arrowstyle='<->',color=gray,lw=.8,shrinkA=0,shrinkB=0))
    ax.text(.97,.96,text,transform=ax.transAxes,ha='right',va='top',fontsize=8.5,color=black)
OUT.mkdir(parents=True,exist_ok=True);QA.mkdir(parents=True,exist_ok=True)
for ext in('pdf','svg'):fig.savefig(OUT/(STEM+'.'+ext),format=ext)
fig.savefig(OUT/(STEM+'.png'),dpi=300)
plt.close(fig)
with(OUT/(STEM+'_data.csv')).open('w',encoding='utf-8',newline='')as f:
    w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
meta=dict(created=datetime.datetime.now().astimezone().isoformat(),figure='Fig18',status='exported_pending_pdf_visual_review',canvas_mm=[180,159],font='Times New Roman',minimum_explicit_font_pt=8.0,native_vector=True,scientific_reference_accepted=False,source_bindings=[bind(SRC),r['diagnostic_csv']]+r['sources'],code=bind(pathlib.Path(__file__)),plot_data=bind(OUT/(STEM+'_data.csv')),sample_count=347,endpoint_count=21,load_coordinate='Cumulative sum of absolute q increments in the first +5 to -5 to second +5 block; not physical time and not proof of internal-state closure.',styles={'native':'blue solid line; points additionally shown in local panels','same_solution_chord':'orange dashed line','coarse_endpoints':'unfilled black squares'},caption_en='Figure 18. Contact-path sampling and paired endpoint comparisons at r = 0.3. (a,b) Native automatic-control states, piecewise-linear chords through endpoints of that same solution, and endpoints from the separate coarse-increment solution are shown for the FLX maximum pressure and joint opening-area fraction. The first +5 to -5 to second +5 load path contains 347 states and 21 endpoints. Cumulative load travel is a path coordinate, not physical time or proof of internal-state closure. (c,d) Descending-branch enlargements expose native-minus-chord discrepancies; these are sampling diagnostics, not solver errors or histories used for fatigue. Maximum pressure is a spatial envelope. Joint area uses COPEN > 1e-4 mm and CPRESS <= 1e-3 MPa, divided by the full reference area; COPEN coverage is 0.997465193. The largest pressure chord discrepancy is -6.950 MPa while the largest paired endpoint-setting pressure difference is 0.0212 MPa. The joint-area chord discrepancy is 3.587 percentage points although all 21 paired endpoint area values agree. Numerical-reference acceptance remains subject to the separate full-frame stress, damage and energy checks.',caption_zh='图18 r=0.3下的接触路径采样及配对末态比较。(a,b)分别比较FLX最大接触压力与联合开口面积率的原自动控制全帧、同一解步末端点弦线及独立粗增量解的末态。首次+5→−5→第二次+5外载路径包含347状态和21端点；累计载荷行程不是物理时间，也不证明内态闭合。(c,d)下降支局部放大揭示原生值相对同解弦线的路径偏差，不将弦线用于疲劳，也不把该偏差称为求解误差。最大压力是空间包络。联合面积判据为COPEN>10^-4 mm且CPRESS≤10^-3 MPa，使用完整参考面积归一化，COPEN覆盖率0.997465193。压力最大弦线偏差−6.950MPa，而设置配对末态最大差0.0212MPa；联合面积弦线偏差3.587个百分点，尽管21个配对末态面积均一致。数值参考设置仍需全帧应力、损伤与完整能量另行验收。',artifacts=[bind(OUT/(STEM+'.'+ext))for ext in('pdf','svg','png')])
meta['runtime']=dict(python_executable=sys.executable,python_version=sys.version,matplotlib_version=matplotlib.__version__,scope='Standalone existing Python interpreter only; no Abaqus command, license, ODB, solver or MATLAB invocation')
meta['math_typography']=dict(variables='q and p use native mathtext Times New Roman italic',operators='Sigma, Delta, max, relations and numerals upright',fallback_fonts=False,data_or_layout_changed=False)
(OUT/'Fig18_caption_and_evidence.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(status=meta['status'],pdf=str(OUT/(STEM+'.pdf')),svg=str(OUT/(STEM+'.svg')),png=str(OUT/(STEM+'.png')),sample_count=len(data)),ensure_ascii=False))
