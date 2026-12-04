import os
from pathlib import Path
import csv,math,json,hashlib
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape
OUT=Path(__file__).resolve().parent
curves=[{k:float(v) for k,v in x.items()} for x in csv.DictReader((OUT/'conditional_probability_curves.csv').open())]
decomp=[{k:(v if k in ['case','event'] else float(v)) for k,v in x.items()} for x in csv.DictReader((OUT/'conditional_joint_exceedance_partition.csv').open())]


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
