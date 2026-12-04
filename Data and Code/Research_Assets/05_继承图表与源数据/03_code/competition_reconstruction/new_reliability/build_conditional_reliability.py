import os
"""Conditional damage-capacity sensitivity from archived finite-cycle damages.
No FE is run. eta=alpha*max(d) is normalized damage, not service time.
Python >=3.10, numpy and reportlab. PNG rendered separately with PyMuPDF.
"""
from pathlib import Path
import json, csv, math, hashlib, struct, ctypes, datetime, shutil
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

OUT=Path(__file__).resolve().parent
DN=OUT/'paired_control_result.json'
MZ=OUT/'zero_active_result.json'
CONFIG=OUT/'conditional_control_probability.json'
CODE=OUT/'controlProbability.m'
SHA=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert SHA(DN)=='757991d15747cb0fd45e02438925ede7b222b8bde4e48ef049748971410ac5b8'
assert SHA(MZ)=='dfe59253347c674ff0c1d02ec99c988b45faf3d11b386df00e61d78992280977'
class MEM(ctypes.Structure):
    _fields_=[('dwLength',ctypes.c_ulong),('dwMemoryLoad',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in ['ullTotalPhys','ullAvailPhys','ullTotalPageFile','ullAvailPageFile','ullTotalVirtual','ullAvailVirtual','ullAvailExtendedVirtual']]
m=MEM();m.dwLength=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
used=m.ullTotalPhys-m.ullAvailPhys;assert used/m.ullTotalPhys<=.85

dn=json.loads(DN.read_text('utf-8-sig'));mz=json.loads(MZ.read_text('utf-8-sig'))
a=next(x for x in dn['inputs'] if x['bolt']=='W3' and x['weld_view']=='weld_DNV_normal')
b=next(x for x in mz['inputs'] if x['pair']=='low_cycle1_to_cycle2' and x['weld_view']=='weld_DNV_normal')
d=np.array(a['cycle1']);e=np.array(b['u']);assert e[0]==0
assert [struct.pack('>d',x).hex() for x in d]==a['cycle1_hex']
assert [struct.pack('>d',x).hex() for x in e]==b['u_num2hex']
cases={'DN63':d,'Pure Mz':e};ratios={k:v/max(v) for k,v in cases.items()}
source=[]
for name,v in cases.items():
    for i,g in enumerate(['main','side','weld']):source.append(dict(case=name,cycle=1,group=g,damage=format(v[i],'.17g'),damage_binary64_be=struct.pack('>d',v[i]).hex(),normalized_damage=format(ratios[name][i],'.17g')))
def csvout(name,rows):
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
csvout('source_finite_cycle_damage.csv',source)
for p in [DN,MZ,CONFIG,CODE]:
    if p.resolve()!=(OUT/p.name).resolve():shutil.copyfile(p,OUT/p.name)
Phi=lambda z:.5*math.erfc(-float(z)/math.sqrt(2))
phi=lambda z:math.exp(-float(z)**2/2)/math.sqrt(2*math.pi)
def sigma(cv):return math.sqrt(math.log1p(cv*cv))
def marginal(eta,r,cv):
    s=sigma(cv)
    return np.array([Phi((math.log(eta*x)+s*s/2)/s) if x>0 else 0. for x in r])
def independent(p):
    if max(p)>=1:return 1.
    return -math.expm1(float(np.log1p(-p).sum()))
nodes,weights=np.polynomial.legendre.leggauss(180);zs=10*nodes;ws=10*weights
def system(eta,r,cv,rho=0.):
    p=marginal(eta,r,cv)
    if rho==0:return independent(p)
    if rho==1:return max(p)
    s=sigma(cv);v=0.
    for z,w in zip(zs,ws):
        pp=np.array([Phi((math.log(eta*x)+s*s/2-s*math.sqrt(rho)*z)/(s*math.sqrt(1-rho))) if x>0 else 0. for x in r])
        v+=w*phi(z)*independent(pp)
    return v
def rank(r,cv):
    s=sigma(cv);p=[]
    for k in range(3):
        if r[k]==0:p.append(0.);continue
        v=0.
        for z,w in zip(zs,ws):
            v+=w*phi(z)*math.prod(Phi(z+math.log(r[k]/r[j])/s) for j in range(3) if j!=k and r[j]>0)
        p.append(v)
    return p
eta=np.geomspace(.2,2.5,251);r=ratios['DN63'];c=.3;pr=rank(r,c)
curves=[]
for x in eta:
    p=marginal(x,r,c)
                                                                                                  
    curves.append(dict(eta=x,lambda_DN63=x/max(d),main_control=pr[0],side_control=pr[1],weld_control=pr[2],main_exceed=p[0],side_exceed=p[1],weld_exceed=p[2],system_cv030_rho0=system(x,r,c),system_cv030_rho050=system(x,r,c,.5),system_cv030_rho1=system(x,r,c,1),frechet_lower=max(p),frechet_upper=min(1.,sum(p)),system_cv010=system(x,r,.1),system_cv050=system(x,r,.5)))
csvout('conditional_probability_curves.csv',curves)
decomp=[]
for name,r0 in ratios.items():
    p=marginal(.7,r0,c)
    events=[float(np.prod(1-p))]+[float(p[i]*np.prod(np.delete(1-p,i))) for i in range(3)]
    events.append(1-sum(events))
    for name0,val in zip(['none','main_only','side_only','weld_only','multiple'],events):decomp.append(dict(case=name,eta=.7,capacity_cv=.3,log_capacity_correlation=0,event=name0,probability=val))
csvout('conditional_joint_exceedance_partition.csv',decomp)

                                                                                
rng=np.random.default_rng(20261130);n=600000;z0=rng.standard_normal((n,1));zg=rng.standard_normal((n,3));checks=[]
for rho in [0.,.5,1.]:
    s=sigma(c);R=np.exp(-s*s/2+s*(math.sqrt(rho)*z0+math.sqrt(1-rho)*zg))
    for x in [.5,.7,1.,1.5]:
        count=int(np.any(x*r[None,:]>=R,axis=1).sum());estimate=count/n;exact=system(x,r,c,rho)
        se=math.sqrt(exact*(1-exact)/n);err=abs(estimate-exact);assert err<=6*se+1/n
        checks.append(dict(rho=rho,eta=x,analytic_or_quadrature=exact,mc_count=count,mc_n=n,mc_estimate=estimate,absolute_error=err,acceptance_bound_6se_plus_1n=6*se+1/n))
R=np.exp(-sigma(c)**2/2+sigma(c)*zg)
winners=np.argmax(r[None,:]/R,axis=1)
rank_mc=np.bincount(winners,minlength=3)/n
for i in range(3):assert abs(rank_mc[i]-pr[i])<=6*math.sqrt(pr[i]*(1-pr[i])/n)+1/n
assert abs(sum(pr)-1)<1e-12
assert all(x['frechet_lower']-1e-12<=x['system_cv030_rho0']<=x['frechet_upper']+1e-12 for x in curves)
assert all(x['frechet_lower']-1e-12<=x['system_cv030_rho050']<=x['frechet_upper']+1e-12 for x in curves)
assert all(sum(x['probability'] for x in decomp if x['case']==name)>1-1e-14 for name in cases)
equal_p=Phi(sigma(c)/2)
equal_closed=1-(1-equal_p)**3
assert abs(system(1,np.ones(3),c)-equal_closed)<1e-14
assert abs(system(1,np.ones(3),c,1)-equal_p)<1e-14
verification=dict(timestamp=datetime.datetime.now().astimezone().isoformat(),memory_used_bytes=used,memory_total_bytes=m.ullTotalPhys,memory_used_fraction=used/m.ullTotalPhys,source_hashes={str(p):SHA(p) for p in [DN,MZ,CONFIG,CODE]},hex_readback=True,monte_carlo_seed=20261130,monte_carlo_checks=checks,rank_quadrature=pr,rank_monte_carlo=rank_mc.tolist(),rank_sum=sum(pr),closed_form_equal_three_group_check=dict(marginal=equal_p,independent=equal_closed,perfect_common_capacity=equal_p),frechet_and_partitions_pass=True,new_FE=False,calibrated_field_failure_probability=False,annualization=False,full_1516=False)
(OUT/'reliability_independent_validation.json').write_text(json.dumps(verification,indent=2,ensure_ascii=False),'utf-8')

                                                                                   
for name,file in [('TNR','times.ttf'),('TNR-I','timesi.ttf'),('TNR-B','timesbd.ttf')]:pdfmetrics.registerFont(TTFont(name,os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts')+'/'+file))
W,H=510.236,419.528;stem='Fig_conditional_fatigue_reliability';pdf=canvas.Canvas(str(OUT/(stem+'.pdf')),pagesize=(W,H));pdf.setTitle('Conditional fatigue-capacity sensitivity')
sv=[f'<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="148mm" viewBox="0 0 {W} {H}">','<rect width="100%" height="100%" fill="white"/>']
COL=['#0059A3','#616E75','#05755C'];INK='#202428';MUL='#76558A'
def rgb(s):return tuple(int(s[i:i+2],16)/255 for i in [1,3,5])
def line(points,color=INK,width=.8,dash=None,fill=None):
    pdf.setStrokeColorRGB(*rgb(color));pdf.setLineWidth(width);pdf.setDash(dash or [])
    p=pdf.beginPath();p.moveTo(points[0][0],H-points[0][1])
    for x,y in points[1:]:p.lineTo(x,H-y)
    if fill:p.close();pdf.setFillColorRGB(*rgb(fill))
    pdf.drawPath(p,stroke=int(width>0),fill=int(fill is not None))
    attrs=f'fill="{fill or "none"}" stroke="{color if width else "none"}" stroke-width="{width}"'
    if dash:attrs+=' stroke-dasharray="'+','.join(str(x) for x in dash)+'"'
    sv.append('<polyline points="'+' '.join(f'{x:.4f},{y:.4f}' for x,y in points)+'" '+attrs+'/>')
def text(x,y,s,size=8.5,font='TNR',anchor='start',rotate=0,color=INK):
    if 'CV' in s:
        assert rotate == 0
        lead,trail=s.split('CV',1)
        parts=[(lead,font,size,0),('C','TNR-I',size,0),('V','TNR',size*.75,size*.2),(trail,font,size,0)]
        widths=[pdfmetrics.stringWidth(v,f,z) for v,f,z,dy in parts]
        start=x-({'start':0,'middle':.5,'end':1}[anchor])*sum(widths)
        for (v,f,z,dy),w in zip(parts,widths):
            text(start,y+dy,v,z,f,'start',0,color)
            start+=w
        return
    pdf.saveState();pdf.translate(x,H-y);pdf.rotate(-rotate);pdf.setFillColorRGB(*rgb(color));pdf.setFont(font,size)
    if anchor=='middle':pdf.drawCentredString(0,0,s)
    elif anchor=='end':pdf.drawRightString(0,0,s)
    else:pdf.drawString(0,0,s)
    pdf.restoreState();style=('font-style="italic"' if font=='TNR-I' else 'font-weight="bold"' if font=='TNR-B' else '')
    sv.append(f'<text x="{x}" y="{y}" font-family="Times New Roman" font-size="{size}" {style} text-anchor="{anchor}" fill="{color}" transform="rotate({rotate},{x},{y})">{escape(s)}</text>')
def label_eta(x,y):
    text(x-3,y,'Normalized damage,',anchor='end');text(x+1,y,'η',font='TNR-I')
def axes(left,top,width=186,height=130,letter='a'):
    text(left-29,top-10,'('+letter+')',10,'TNR-B')
    line([(left,top),(left,top+height),(left+width,top+height)],width=.65)
    for v in [0,.25,.5,.75,1]:
        y=top+height*(1-v);line([(left-3,y),(left,y)],width=.6);text(left-6,y+2.7,format(v,'.2g'),anchor='end',size=8)
    for v in [.2,.5,1,2]:
        x=left+width*math.log(v/.2)/math.log(2.5/.2);line([(x,top+height),(x,top+height+3)],width=.6);text(x,top+height+13,str(v),anchor='middle',size=8)
    label_eta(left+width*.64,top+height+27)
    text(left-32,top+height/2,'Probability',anchor='middle',rotate=-90)
    return lambda x,y:(left+width*math.log(x/.2)/math.log(2.5/.2),top+height*(1-y))
def curve(mapper,field,color=INK,dash=None,width=1.05):line([mapper(x['eta'],x[field]) for x in curves],color,width,dash)
def legend(x,y,items):
    for k,(s,col,dash) in enumerate(items):
        line([(x,y+12*k-2),(x+16,y+12*k-2)],col,1.0,dash);text(x+21,y+12*k,s,8)
pa=axes(49,29,letter='a')
for field,col,dash in [('main_control',COL[0],[4,2]),('side_control',COL[1],[4,2]),('weld_control',COL[2],[4,2]),('system_cv030_rho0',INK,None)]:curve(pa,field,col,dash)
legend(58,42,[('System threshold',INK,None),('Main-bolt control',COL[0],[4,2]),('Side-bolt control',COL[1],[4,2]),('Weld control',COL[2],[4,2])])
text(219,146,'CV = 0.30',7.8,anchor='end')

                                                                                 
left,top,width,height=305,29,184,130;text(left-30,top-10,'(b)',10,'TNR-B')
line([(left,top),(left,top+height),(left+width,top+height)],width=.65)
for v in [0,.25,.5,.75,1]:
    yy=top+height*(1-v);line([(left-3,yy),(left,yy)],width=.6);text(left-6,yy+2.7,format(v,'.2g'),anchor='end',size=8)
text(left-32,top+height/2,'Event probability',anchor='middle',rotate=-90)
eventcols=['#ECEFF1',*COL,MUL]
for x,name in [(327,'DN63'),(381,'Pure Mz')]:
    acc=0
    for k,row in enumerate([x for x in decomp if x['case']==name]):
        y1=top+height*(1-acc);acc+=row['probability'];y2=top+height*(1-acc)
        line([(x,y1),(x+31,y1),(x+31,y2),(x,y2),(x,y1)],INK,.35,fill=eventcols[k])
    if name=='Pure Mz':
        text(x+6,top+height+13,'Pure',8,anchor='end');text(x+9,top+height+13,'M',8,font='TNR-I');text(x+16.4,top+height+15,'z',6,font='TNR-I')
    else:text(x+15.5,top+height+13,name,8,anchor='middle')
for k,(label,col) in enumerate(zip(['None','Main only','Side only','Weld only','Multiple'],eventcols)):
    yy=top+12+19*k;line([(428,yy-6),(434,yy-6),(434,yy),(428,yy),(428,yy-6)],INK,.3,fill=col);text(438,yy,label,7.7)
text(361,top+height+27,'η',8,font='TNR-I');text(367,top+height+27,'= 0.70; CV = 0.30',8)

pc=axes(49,241,letter='c')
pts=[pc(x['eta'],x['frechet_lower']) for x in curves]+[pc(x['eta'],x['frechet_upper']) for x in reversed(curves)]
line(pts,'#E5E9EB',0,fill='#E5E9EB')
for field,col,dash in [('system_cv030_rho0',INK,None),('system_cv030_rho050','#60686D',[5,2]),('system_cv030_rho1','#9A9FA2',[1,2])]:curve(pc,field,col,dash,1.25)
legend(58,254,[('Independent',INK,None),('Log correlation 0.5','#60686D',[5,2]),('Common capacity','#9A9FA2',[1,2])])
text(58,294,'Shading: dependence bounds',7.7)

pd=axes(305,241,letter='d')
for field,col,dash in [('system_cv010',INK,[5,2]),('system_cv030_rho0',INK,None),('system_cv050',INK,[1,2])]:curve(pd,field,col,dash,1.2)
legend(314,254,[('CV = 0.10',INK,[5,2]),('CV = 0.30',INK,None),('CV = 0.50',INK,[1,2])])
pdf.save();sv.append('</svg>');(OUT/(stem+'.svg')).write_text('\n'.join(sv),'utf-8')
print(json.dumps({'figure':stem,'source_damage':d.tolist(),'rank':pr,'rank_mc':rank_mc.tolist(),'eta07_independent':system(.7,r,.3),'eta07_common':system(.7,r,.3,1),'partition':decomp,'maximum_mc_error':max(x['absolute_error'] for x in checks)},indent=2))
