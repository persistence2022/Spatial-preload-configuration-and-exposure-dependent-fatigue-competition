import os
"""Vector numerical-comparison figure; reads sealed results, launches no solver.

CSV suffix 'new' is the more resolved comparator r, while suffix 'reference'
is c. This explicit mapping is essential to reproduce the registered targets.
"""
import csv, datetime, hashlib, json, math, os, pathlib, sys
OUT = pathlib.Path(__file__).resolve().parent
S3 = OUT.parents[1]
QA = S3/'06_审查记录'/'fatigue'/'increment_acceptance'/'Fig19_visual_QA'
os.environ.setdefault('MPLCONFIGDIR', str(QA/'matplotlib_cache'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager, ticker
from matplotlib.lines import Line2D

STEM = 'Fig19_group_stability_and_local_deviations'
REVIEW = S3/'06_审查记录'/'fatigue'/'increment_acceptance'/'independent_completed_three_way_review.json'
FORMAL = S3/'04_结果'/'increment_acceptance'/'kk_r030_original_controls_acceptance_all_converged'/'increment_acceptance_comparison.json'
IDS = ['kk_r030_original_controls_acceptance_all_converged',
       'kk_r030_original_controls_acceptance_step_endpoints_explicit', 'kk_r030_tower48']
COMPS = ['same_solution_sampling', 'endpoint_solver_control']
POPS = ['main', 'side', 'weld_sector', 'weld_normal']
LABELS = ['Main bolts', 'Side bolts', 'Weld direction', 'Weld normal']

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576), b''): h.update(b)
    return h.hexdigest()

def bind(p):
    return dict(path=str(p.relative_to(S3)), bytes=p.stat().st_size, sha256=sha(p))

def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')

review = load(REVIEW)
assert sha(FORMAL) == review['formal_comparison_sha256']
assert review['all96_common_grid_deg'] == 2.5
assert review['coverage']['hotspot_count'] == 48 and review['coverage']['station_count'] == 1396
bindings = review['source_bindings'] + review['comparison_csv_bindings']
for b in bindings:
    assert sha(S3/b['path']) == b['sha256'], b['path']
source_before = [bind(REVIEW),bind(FORMAL)] + [bind(S3/b['path']) for b in bindings]
summaries = {(s['output_id'],s['scenario']):s for s in review['assessment_summaries']}
point_stats = []
checks = []
for comp in COMPS:
    for pop in POPS:
        source = FORMAL.parent/(comp+'_'+pop+'_fixed_points.csv')
        with source.open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        metrics = ['D_EC3','D_F1','D_W3'] if pop in ('main','side') else ['damage_per_block']
        Rr=np.array([float(x['stress_range_new_MPa']) for x in rows])
        Rc=np.array([float(x['stress_range_reference_MPa']) for x in rows])
        eta=np.abs(Rc-Rr)/np.maximum(.1,.01*Rr)
        er=next(x for x in review['stress_range_threshold_review'] if x['comparison']==comp and x['population']==pop)
        assert len(rows)==er['count']
        assert int(np.count_nonzero(eta>1))==er['failed_range_target']
        assert math.isclose(float(eta.max()),er['max_normalized_range_target_ratio'],rel_tol=1e-12,abs_tol=1e-12)
        checks.append(dict(comparison=comp,population=pop,kind='range',count=len(rows),passed=True))
        for metric in metrics:
            Dr=np.array([float(x[metric+'_new']) for x in rows])
            Dc=np.array([float(x[metric+'_reference']) for x in rows])
            Dg=float(Dr.max())
            sig=Dr>=.001*Dg
            e=np.abs(Dc[sig]-Dr[sig])/Dr[sig]
            low=np.abs(Dc[~sig]-Dr[~sig])/Dg
            expected=next(x for x in review['damage_threshold_review'] if x['comparison']==comp and x['population']==pop and x['metric']==metric)
            assert int(sig.sum())==expected['significant_count']
            assert int(np.count_nonzero(e>.05))==expected['significant_relative_target_failed']
            assert int(np.count_nonzero(low>.001))==expected['low_scaled_target_failed']
            assert math.isclose(float(e.max()),expected['max_relative_at_significant_points'],rel_tol=1e-12,abs_tol=1e-12)
            s=dict(comparison=comp,population=pop,metric=metric,point_count=len(rows),
                   reference_group_max=Dg,candidate_group_max=float(Dc.max()),
                   significant_count=int(sig.sum()),damage_target_exceeded=int(np.count_nonzero(e>.05)),
                   low_count=int((~sig).sum()),low_target_exceeded=int(np.count_nonzero(low>.001)),
                   damage_error_percent_quantiles={str(p):float(np.percentile(e*100,p)) for p in (0,25,50,75,95,99,100)},
                   maximum_range_target_ratio=float(eta.max()),range_target_exceeded=int(np.count_nonzero(eta>1)),
                   range_target_ratio_quantiles={str(p):float(np.percentile(eta,p)) for p in (0,25,50,75,95,99,100)},
                   zero_reference_positive_candidate=int(np.count_nonzero((Dr==0)&(Dc>0))),
                   positive_reference_zero_candidate=int(np.count_nonzero((Dr>0)&(Dc==0))),
                   reference_output=expected['reference_output'],candidate_output=expected['candidate_output'])
            point_stats.append(s)
            checks.append(dict(comparison=comp,population=pop,kind=metric,count=len(rows),passed=True))
        del rows

shown=[x for x in point_stats if x['metric'] in ('D_EC3','damage_per_block')]
def stat(comp,pop): return next(x for x in shown if x['comparison']==comp and x['population']==pop)

groups=[]
for key,label in [('main_D','Main bolts'),('side_D','Side bolts'),('weld_sector_D','Weld direction'),('weld_normal_D','Weld normal')]:
    values=[summaries[(oid,'EC3')][key] for oid in IDS]
    groups.append(dict(group=label,metric=key,damages=values,percent_change_from_full=[100*(v/values[0]-1) for v in values]))
competition=[]
for scenario in ('EC3','F1','W3'):
    for weld in ('sector','normal'):
        a=[summaries[(oid,scenario)] for oid in IDS]
        bv=[x['all_bolt_D'] for x in a]; wv=[x['weld_'+weld+'_D'] for x in a]
        lo=math.log(min(bv)/max(wv)); hi=math.log(max(bv)/min(wv))
        expected=next(x for x in review['C_numerical_sensitivity_intervals'] if x['comparison']=='endpoint_solver_control' and x['scenario']==scenario and x['weld_definition']==weld)
        assert np.allclose([lo,hi],expected['numerical_sensitivity_interval'],atol=1e-14,rtol=1e-12)
        c=[x['C_'+weld] for x in a]
        competition.append(dict(scenario=scenario,weld_definition=weld,C_values=c,numerical_envelope=[lo,hi],deviation_from_full=[lo-c[0],hi-c[0]],statistical_CI=False,mode_sign_stable=not(lo<=0<=hi)))
        checks.append(dict(kind='competition_envelope',scenario=scenario,weld_definition=weld,passed=True))

for name in ('times.ttf','timesbd.ttf','timesi.ttf','timesbi.ttf'):
    font_manager.fontManager.addfont(os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts')+'/'+name)
plt.rcParams.update({'font.family':'Times New Roman','font.size':8.5,'axes.titlesize':9.5,'axes.labelsize':8.5,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'axes.linewidth':.65,'lines.linewidth':1.05,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','axes.unicode_minus':True,'savefig.facecolor':'white','figure.facecolor':'white','mathtext.fontset':'custom','mathtext.rm':'Times New Roman','mathtext.it':'Times New Roman:italic','mathtext.bf':'Times New Roman:bold','mathtext.sf':'Times New Roman','mathtext.tt':'Times New Roman','mathtext.cal':'Times New Roman:italic','mathtext.fallback':None})
blue='#255F8B'; orange='#BE6B19'; black='#202020'; grey='#68737B'; teal='#39836A'
fig=plt.figure(figsize=(180/25.4,202/25.4))
gs=fig.add_gridspec(2,2,left=.112,right=.977,bottom=.117,top=.902,wspace=.37,hspace=.58,height_ratios=[1,1])
axA=fig.add_subplot(gs[0,0]);axB=fig.add_subplot(gs[0,1]);axC=fig.add_subplot(gs[1,0])
sub=gs[1,1].subgridspec(1,2,width_ratios=[1.18,1],wspace=.22)
axD=fig.add_subplot(sub[0,0]);axE=fig.add_subplot(sub[0,1],sharey=axD)
for ax in (axA,axB,axC,axD,axE):
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(direction='out',length=3,width=.6,pad=2.5)
    ax.grid(axis='x' if ax in (axB,axD,axE) else 'y',color='#DFE4E7',lw=.45,zorder=0)

                                                                                          
x=np.arange(4)
for j,(color,marker,offset,label) in enumerate([(black,'o',-.17,'Full frames'),(blue,'s',0,'Same-solution endpoints'),(orange,'^',.17,'Coarse-setting endpoints')]):
    axA.plot(x+offset,[g['percent_change_from_full'][j] for g in groups],ls='none',marker=marker,ms=4,mfc='white' if j==1 else color,mec=color,mew=.8,color=color,label=label,zorder=4-j)
axA.axhline(0,color=grey,lw=.7)
axA.set_xticks(x,['Main\nbolts','Side\nbolts','Weld\ndirection','Weld\nnormal'])
axA.set_xlim(-.55,3.55);axA.set_ylim(-.28,.24)
axA.set_yticks([-.2,-.1,0,.1,.2])
axA.set_ylabel(r'Change in group maximum $D$ (%)')
axA.set_title('(a) Group maxima across three routes',loc='left',pad=14)
axA.legend(loc='upper left',frameon=False,handlelength=1,handletextpad=.5,labelspacing=.35,borderpad=0)
axA.text(.02,-.25,'EC3 bolts; D-curve welds\nRelative to full-frame group maxima',transform=axA.transAxes,ha='left',va='top',fontsize=8,color=grey)

                                                                                 
for i,pop in enumerate(POPS):
    for j,(comp,col,marker,offset) in enumerate(zip(COMPS,[blue,orange],['o','^'],[.15,-.15])):
        s=stat(comp,pop);q=s['damage_error_percent_quantiles'];y=3-i+offset
        axB.plot([q['50'],q['99']],[y,y],color=col,lw=.8,zorder=2)
        axB.plot([q['50'],q['95']],[y,y],color=col,lw=4,solid_capstyle='butt',alpha=1,zorder=3)
        axB.plot(q['50'],y,marker=marker,ms=3.8,color=col,mec='white',mew=.4,zorder=4)
        axB.plot(q['100'],y,marker='x',ms=4.3,mew=.8,color=col,zorder=4)
axB.axvline(5,color=black,lw=.8,ls=(0,(3,2)),zorder=1)
axB.set_xscale('symlog',linthresh=.1,linscale=.55)
axB.set_xlim(-.008,180);axB.set_ylim(-.5,3.9)
axB.set_xticks([0,.1,1,5,100]);axB.set_xticklabels(['0','0.1','1','5','100'])
axB.set_yticks([3,2,1,0],LABELS)
axB.set_title('(b) Local damage-deviation distribution',loc='left',pad=14)
axB.set_xlabel(r'$100|D_{\mathrm{c}}-D_{\mathrm{r}}|/D_{\mathrm{r}}$ (%)',labelpad=6)
axB.text(.97,.97,'5% target',transform=axB.transAxes,ha='right',va='top',fontsize=8)
axB.legend(handles=[Line2D([0],[0],color=blue,marker='o',ms=3.5,label='Sampling'),Line2D([0],[0],color=orange,marker='^',ms=3.5,label='Solver settings')],loc='upper left',bbox_to_anchor=(0,1.035),frameon=False,ncol=2,columnspacing=.7,handlelength=1.15,handletextpad=.4,borderpad=0)
axB.text(.0,-.25,'Thick: median–95th; thin: to 99th; ×: maximum\nSignificant points only; linear scale below 0.1%',transform=axB.transAxes,ha='left',va='top',fontsize=8,color=grey)

                                                                          
for j,(comp,color,offset) in enumerate(zip(COMPS,[blue,orange],[-.18,.18])):
    values=[stat(comp,p)['maximum_range_target_ratio'] for p in POPS]
    bars=axC.bar(x+offset,values,width=.30,color=color,edgecolor='none',zorder=3)
    for i,(bar,v) in enumerate(zip(bars,values)):
        n=stat(comp,POPS[i])['range_target_exceeded']
        axC.text(bar.get_x()+bar.get_width()/2,v+.35,str(n),ha='center',va='bottom',fontsize=8,color=color)
axC.axhline(1,color=black,lw=.8,ls=(0,(3,2)),zorder=4)
axC.set_xticks(x,['Main\nbolts','Side\nbolts','Weld\ndirection','Weld\nnormal'])
axC.set_ylim(0,19.0);axC.set_yticks([0,1,5,10,15]);axC.set_xlim(-.55,3.55)
axC.set_ylabel(r'Maximum range-target ratio, $\eta_{\mathrm{R}}$')
axC.set_title('(c) Stress-range targets at all points',loc='left',pad=14)
axC.text(.02,.96,'Numbers: points exceeding target\nDenominators: 34,560 / 103,680 / 68,404 / 1,396',transform=axC.transAxes,ha='left',va='top',fontsize=8,color=grey)
axC.text(.02,-.25,r'$\eta_{\mathrm{R}}=|R_{\mathrm{c}}-R_{\mathrm{r}}|/\max(0.1\ \mathrm{MPa},0.01R_{\mathrm{r}})$'+'\nDashed line: numerical target',transform=axC.transAxes,ha='left',va='top',fontsize=8,color=grey)

                                                                        
for i,c in enumerate(competition):
    y=5-i;color=blue if c['weld_definition']=='sector' else teal
    lo,hi=c['numerical_envelope'];v=c['C_values'][0]
    axD.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='o' if c['weld_definition']=='sector' else 's',ms=3.8,color=color,elinewidth=1,capsize=2.5,capthick=.8,zorder=3)
    dlo,dhi=np.array(c['deviation_from_full'])*1000
    axE.plot([dlo,dhi],[y,y],color=color,lw=2.2,zorder=3)
    axE.plot([dlo,dhi],[y,y],ls='none',marker='|',ms=6,color=color,mew=.9,zorder=4)
    axE.plot(0,y,marker='o' if c['weld_definition']=='sector' else 's',ms=3.5,color=color,mec='white',mew=.35,zorder=5)
axD.axvline(0,color=black,lw=.8,ls=(0,(3,2)));axE.axvline(0,color=black,lw=.65,ls=(0,(3,2)))
axD.set_xlim(-.5,1.82);axD.set_xticks([0,1]);axD.set_ylim(-.7,6.2)
axD.set_yticks(range(5,-1,-1),['EC3 · dir.','EC3 · normal','F1 · dir.','F1 · normal','W3 · dir.','W3 · normal'])
axD.set_xlabel(r'$C=\ln(D_{\mathrm{b}}/D_{\mathrm{w}})$',labelpad=6)
axD.annotate('−0.0229',xy=(competition[3]['C_values'][0],2),xytext=(7,0),textcoords='offset points',fontsize=8,color=teal,ha='left',va='center')
axE.tick_params(axis='y',left=False,labelleft=False)
axE.set_xlim(-3.9,1.15);axE.set_xticks([-3,0,1]);axE.set_xlabel(r'$10^3(C-C_{\mathrm{full}})$',labelpad=6)
axD.set_title('(d) Competition and numerical sensitivity',loc='left',pad=14)
axD.text(.03,.97,'Absolute value',transform=axD.transAxes,va='top',ha='left',fontsize=8,color=grey)
axE.text(.02,.97,'Envelope offset',transform=axE.transAxes,va='top',ha='left',fontsize=8,color=grey)
axD.text(0,-.25,'Direction / normal weld definitions\nIntervals: numerical sensitivity, not confidence',transform=axD.transAxes,ha='left',va='top',fontsize=8,color=grey)

fig.text(.112,.978,r'$r=0.3$  |  $+5\ \rightarrow\ -5\ \rightarrow\ +5$  |  Common angular grid: 2.5°',fontsize=9,va='top',ha='left')
OUT.mkdir(parents=True,exist_ok=True);QA.mkdir(parents=True,exist_ok=True)
for ext in ('pdf','svg'):fig.savefig(OUT/(STEM+'.'+ext),format=ext)
fig.savefig(OUT/(STEM+'.png'),dpi=300)
plt.close(fig)

data=dict(group_maxima=groups,point_distributions=point_stats,competition=competition,
          reference_mapping={'new_suffix':'r, more finely resolved numerical comparator','reference_suffix':'c, lower-resolution candidate'},
          quantile_method='numpy.percentile linear interpolation; all significant points retained, no independent-sample assumption',
          common_grid_deg=2.5,coverage=review['coverage'])
datafile=OUT/(STEM+'_data.json');save(datafile,data)
smallcsv=OUT/(STEM+'_point_quantiles.csv')
flat=[]
for s in point_stats:
    f={k:v for k,v in s.items() if not isinstance(v,dict)}
    f.update({'damage_percent_q'+k:v for k,v in s['damage_error_percent_quantiles'].items()})
    f.update({'range_ratio_q'+k:v for k,v in s['range_target_ratio_quantiles'].items()});flat.append(f)
with smallcsv.open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
assert source_before==[bind(REVIEW),bind(FORMAL)]+[bind(S3/b['path']) for b in bindings]
save(QA/'Fig19_data_validation.json',dict(status='passed',checks=checks,check_count=len(checks),source_binding_count=len(source_before),source_files_unchanged=True,scientific_reference_accepted=False))
caption_en=('Figure 19. Stable group maxima and control modes coexist with local numerical deviations at preload state r = 0.3. '
 'The prescribed external-load block is the first +5 to −5 to second +5 excursion, not an observed service history or an annual exposure. '
 'All routes use the same 2.5° material-direction grid, 96 bolts, and 48 registered weld locations with 1,396 DNV-reading-point stations. '
 '(a) Group-maximum Miner damage relative to the automatic-control full-frame result: 347 frames, 21 endpoints from that same solution, and 21 endpoints from the separate coarse-control solution. '
 'Full-frame EC3 main/side maxima are 2.447367525×10^-5 and 3.943893667×10^-6; D-curve direction/normal weld maxima are 1.965537546×10^-5 and 1.435424657×10^-5. '
 'All full-frame and same-solution endpoint group maxima coincide. The coarse main-bolt maximum differs by −0.2393%. '
 '(b) Absolute pointwise damage deviations for EC3 bolts and D-curve welds, restricted separately in each population to Dr ≥ 0.001 Dg, where Dg is that population’s finer-comparator maximum. '
 'The paired comparisons are full-frame versus same-solution endpoints (sampling), and automatic-control endpoints versus coarse-setting endpoints (solver settings, including installation history). '
 'Subscripts r and c denote the more finely resolved comparator and the less resolved candidate, respectively; r does not imply accepted scientific reference. '
 'Thick segments run from median to 95th percentile, thin segments continue to the 99th, and crosses show maxima. The axis is linear below 0.1% and logarithmic above it. '
 'These are distributions over correlated material/direction computation points, not independent samples or sampling confidence intervals. '
 'Sampling misses one significant direction-weld point by 5.1678%, whereas endpoint-setting comparison exceeds 5% at 2,544 of 27,798 significant main-bolt points and 21 of 21,302 significant side-bolt points. '
 'Low-contribution points use the separate absolute/group-normalized target and are retained in the accompanying data. '
 '(c) Maximum stress-range target ratio over all points; labels give the number exceeding unity. The range target is |Rc−Rr| ≤ max(0.1 MPa,0.01 Rr), distinct from the damage filter. '
 '(d) C for three bolt resistance scenarios and two weld definitions, with full-frame values and a magnified numerical-sensitivity envelope. '
 'For each scenario/definition, the envelope is [ln(min Db/max Dw),ln(max Db/min Dw)] across the three routes, using group maxima; it is not a statistical confidence interval. '
 'Each mode sign remains unchanged across these numerical comparisons, while the resistance scenario changes the sign. Direction-weld results are the stated fixed-material-direction condition, not unrestricted nonproportional DNV fatigue. '
 'The figure diagnoses numerical sensitivity and does not by itself accept the full scientific reference or identify a sole causal source for the differences.')
caption_zh=('图19 预紧状态r=0.3下，群体极值和控制模式稳定与局部数值偏差并存。比较首次+5→−5→第二次+5规定外载块，不作实测服役时序或年化暴露。三路共同使用2.5°材料方向网格、全部96栓与48注册焊趾位置的1396个DNV取点站。'
 '(a)以原自动控制347全帧的各群最大损伤为基准，比较同解21端点及独立粗控制21端点。全帧与同解端点各群峰值相同，粗控制主栓群峰仅低约0.2393%。绝对损伤值保留于数据与英文图注。'
 '(b)分别在各群细比较解Dg下筛选Dr≥0.001Dg的显著材料点/方向点，展示EC3螺栓及D曲线焊缝逐点损伤偏差。蓝色为同一解全帧—末帧采样比较；橙色为自动控制端点—粗控制端点的设置比较，后者包含安装历史差异。r为较细数值比较基准，不自动等于已验收科学参考。粗线为中位至95分位，细线延至99分位，叉号为最大值；横轴0.1%以下线性、以上对数。相关FE计算点的分位区间不作独立样本抽样置信区间。采样比较存在1个显著焊方向点漏损伤5.1678%；设置比较有2544/27798个显著主栓点和21/21302个显著侧栓点超过5%。低贡献点使用独立群归一化绝对目标，数据中保留。'
 '(c)全部点的应力范围目标比最大值，数字为超限点数；目标|Rc−Rr|≤max(0.1MPa,0.01Rr)，并非损伤显著性筛选。'
 '(d)三螺栓抗力情景、两焊缝定义的竞争指标C和放大的数值敏感性包络。包络为三路群峰的[ln(minDb/maxDw),ln(maxDb/minDw)]，不是统计置信区间。各抗力/定义组合在本次数值比较中符号保持，但抗力情景会改变符号。焊方向为已声明固定材料方向条件，不等同任意非比例多轴DNV评价。本图用于数值审查，不凭群峰一致宣布整体参考验收，也不将设置差异全部归因于单一积分步长因素。')
meta=dict(figure='Fig19',created=datetime.datetime.now().astimezone().isoformat(),status='exported_pending_pdf_visual_review',canvas_mm=[180,202],font='Times New Roman',minimum_explicit_font_pt=8,native_vector=True,common_angle_grid_deg=2.5,scientific_reference_accepted=False,FE_launched=False,MATLAB_launched=False,full_spectrum_recomputed=False,
          sources=source_before,code=bind(pathlib.Path(__file__)),plot_data=[bind(datafile),bind(smallcsv)],data_validation=bind(QA/'Fig19_data_validation.json'),
          caption_en=caption_en,caption_zh=caption_zh,styles={'route_a':'black filled circle: full frame; blue open square: same-solution endpoints; orange triangle: coarse-setting endpoints','comparison_bc':'blue circle/bar: sampling; orange triangle/bar: solver settings, including installation history','definition_d':'blue circle: fixed direction; green square: fixed normal'},
          runtime=dict(python_executable=sys.executable,python_version=sys.version,matplotlib_version=matplotlib.__version__,numpy_version=np.__version__,scope='Standalone existing interpreter for figures only; no Abaqus command, ODB, FE or MATLAB'),
          mathematical_typography='Variables in native Times New Roman math italics; descriptive subscripts, operators and numerals upright',
          artifacts=[bind(OUT/(STEM+'.'+ext)) for ext in ('pdf','svg','png')])
save(OUT/'Fig19_caption_and_evidence.json',meta)
print(json.dumps(dict(status=meta['status'],checks=len(checks),sources=len(source_before),figure=str(OUT/(STEM+'.pdf')),bytes=(OUT/(STEM+'.pdf')).stat().st_size),ensure_ascii=False))
