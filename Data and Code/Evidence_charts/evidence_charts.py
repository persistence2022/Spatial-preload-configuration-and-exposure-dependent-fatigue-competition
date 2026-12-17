"""Create the load-domain and local-mechanics figures from the archived numerical tables."""
import csv,math,sys,html,json
from pathlib import Path
import numpy as np
root=Path(sys.argv[2]) if __name__=='__main__' and len(sys.argv)>2 else Path(__file__).resolve().parents[1]
blue='#0059A3'
purple='#7A5195'
grey='#616E75'
teal='#00856B'
amber='#D55E00'
ink='#193753'
light='#DBE4EB'
def table(path,**test):
    with (root/path).open(encoding='utf-8-sig') as f:
        return [v for v in csv.DictReader(f) if all(v[k]==str(x) for k,x in test.items())]
class Chart:
    def __init__(self,stem):
        self.stem=stem
        self.objects=[]
    def line(self,x,y,X,Y,c=ink,w=.7,d=0):
        self.path([(x,y),(X,Y)],c,w,d)
    def path(self,v,c,w=1.2,d=0):
        points=[list(map(float,p)) for p in v]
        assert all(-.1<=x<=536 and -.1<=y<=334 for x,y in points)
        self.objects.append(['line',points,c,w,d])
    def text(self,x,y,t,size=9,c=ink,anchor='middle',b=False,rotate=False):
        self.objects.append(['text',x,y,str(t),size,c,anchor,b,rotate])
    def dot(self,x,y,c,kind=0,r=2.4):
        self.objects.append(['symbol',float(x),float(y),c,kind,r])
    def key(self,x,y,items):
        for t,c,d,l in items:
            self.line(x,y,x+14,y,c,1.25,d)
            self.dot(x+7,y,c,d,2.0)
            self.text(x+17,y+3,t,8.4,c,'start')
            x+=l
    def axes(self,n,xlims,ylims,xt,yt,xl,yl,xtl=None):
        x=47+n%2*266;y=30+n//2*166;w=204;h=100
        self.text(x-42,y-14,'('+'abcd'[n]+')',11,ink,'start',True)
        self.text(x+w/2,y+h+30,xl)
        self.text(x-34,y+h/2+3,yl,9,ink,'middle',False,True)
        xx=lambda v:x+w*(v-xlims[0])/(xlims[1]-xlims[0])
        yy=lambda v:y+h-h*(v-ylims[0])/(ylims[1]-ylims[0])
        self.line(x,y,x,y+h)
        self.line(x,y+h,x+w,y+h)
        for v in yt:
            self.line(x-3,yy(v),x,yy(v))
            self.text(x-6,yy(v)+3,str(v).replace('-','−'),8.3,ink,'end')
            if v>ylims[0]:self.line(x+.5,yy(v),x+w,yy(v),light,.4)
        for k,v in enumerate(xt):
            self.line(xx(v),y+h,xx(v),y+h+3)
            self.text(xx(v),y+h+13,str(xtl[k] if xtl else v).replace('-','−'),8.3)
        return xx,yy
    def series(self,x,y,X,Y,c,d=0,step=1,r=2.2):
        p=[(x(v),y(z))for v,z in zip(X,Y)]
        self.path(p,c,1.15,d)
        for h,j in p[::step]:self.dot(h,j,c,d,r)
    def save(self,out):
        out.mkdir(exist_ok=True,parents=True)
        raw=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 536 334" width="536pt" height="334pt">','<rect x="0" y="0" width="536" height="334" fill="white"/>']
        for obj in self.objects:
            if obj[0]=='text':
                _,x,y,t,size,c,a,b,rot=obj
                rr=f' transform="rotate(-90 {x} {y})"' if rot else ''
                raw.append(f'<text x="{x:.3f}" y="{y:.3f}" text-anchor="{a}" font-family="Times New Roman" font-size="{size}" font-weight="{700 if b else 400}" fill="{c}"{rr}>{html.escape(t)}</text>')
            if obj[0]=='line':
                _,p,c,w,d=obj
                pts=' '.join(f'{x:.4f},{y:.4f}' for x,y in p)
                dash=['',' stroke-dasharray="4 2"',' stroke-dasharray="1.4 2"',' stroke-dasharray="5 2 1 2"'][d]
                raw.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{dash}/>')
            if obj[0]=='symbol':
                _,x,y,c,k,r=obj
                if k==0:raw.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
                else:
                    offsets={1:[(-r,-r),(r,-r),(r,r),(-r,r)],2:[(0,-r*1.3),(1.2*r,r),(-1.2*r,r)],3:[(0,-1.3*r),(1.3*r,0),(0,1.3*r),(-1.3*r,0)]}[k]
                    pts=' '.join(f'{x+u:.3f},{y+v:.3f}'for u,v in offsets)
                    raw.append(f'<polygon points="{pts}" fill="white" stroke="{c}" stroke-width="1"/>')
        raw.append('</svg>')
        (out/(self.stem+'.svg')).write_text('\n'.join(raw),encoding='utf-8')
        (out/(self.stem+'.json')).write_text(json.dumps(self.objects,ensure_ascii=False),encoding='utf-8')
def exposure(out):
    f=Chart('Figure16')
    db=table('Load_domain/Results/paired_controllers.csv',resistance='W3')
    d={b:[v for v in db if v['branch']==b] for b in ('descending','ascending')}
    x,y=f.axes(0,[3.63,5.03],[0,2.15],[3.7,4,4.3,4.6,4.9],[0,0.5,1,1.5,2],'Upper load coordinate','Main / weld damage')
    f.key(44,14,[('DNV sector',teal,0,81),('IIW sector',purple,1,80)])
    for w,c,k in [('DNV_sector',teal,0),('IIW_sector',purple,1)]:
        v=sorted([a for a in d['descending'] if a['weld']==w and a['route'] in ('upper_scan','support')],key=lambda z:float(z['q_max']))
        f.series(x,y,[float(a['q_max'])for a in v],[float(a['main_225'])/float(a['weld_225']) for a in v],c,k,13)
    f.line(x(3.64),y(1),x(5.03),y(1),grey,.8,1)
    f.text(x(3.75),y(1.78),'225°',9,ink,'start',True)
    f.text(x(3.75),y(1.34),'Lower end −4.9577',8.3,grey,'start')
    x,y=f.axes(1,[-.3,3.3],[-.35,1.32],list(range(4)),[0,0.4,0.8,1.2],'Exposure','Log of main peak ratio',['Full','Max cell','Equal','Counts'])
    f.key(308,14,[('Descending',blue,0,94),('Ascending',purple,1,84)])
    f.line(x(-.29),y(0),x(3.3),y(0),grey,.8,1)
    for i,(b,c) in enumerate([('descending',blue),('ascending',purple)]):
        for j,u in enumerate(('full_retrace','support','equal_bins','source_counts')):
            row,=[v for v in d[b] if v['route']==u and v['weld']=='IIW_sector']
            value=math.log10(float(row['main_gain']));t=x(j+(i-.5)*.19)
            f.line(t,y(0),t,y(value),c,1.2,i);f.dot(t,y(value),c,i)
    f.text(x(2.98),y(.945),'225° / 45°',9,ink,'end')
    a=table('Load_domain/Results/cell_damage.csv',branch='descending',layout_deg=225)
    a.sort(key=lambda r:-float(r['q_max']))
    x,y=f.axes(2,[-.04,3.25],[-3,103],[0,1,2,3],[0,25,50,75,100],'Cells ranked by upper end','Cumulative share (%)',['1','10','100','1000'])
    f.key(36,180,[('Equal · 21',blue,0,74),('Counts · 16',purple,1,77),('Counts',grey,2,54)])
    for col,c,k in [('main_W3_equal_bins',blue,0),('main_W3_source_counts',purple,1),('source_count',grey,2)]:
        weights=np.array([float(v[col])for v in a])
        if k==1:weights*=np.array([float(v['source_count'])for v in a])
        Y=100*np.cumsum(weights)/weights.sum()
        ids=list(range(len(a)))
        f.series(x,y,[math.log10(j+1)for j in ids],Y[ids],c,k,240,1.9)
        print(col,Y[9])
    x,y=f.axes(3,[-.6,3.6],[-.8,34],[0,1,2,3],[0,8,16,24,32],'Weld assessment','Tie radius (%)',['D-S','D-N','I-S','I-N'])
    f.key(314,180,[('45°',blue,0,55),('225°',purple,1,60)])
    for j,u in enumerate(('DNV_sector','DNV_normal','IIW_sector','IIW_normal')):
        row,=[v for v in d['descending']if v['route']=='source_counts'and v['weld']==u]
        for k,c in enumerate((blue,purple)):
            z=100*float(row['group_tie_'+('45','225')[k]])
            print('margin',u,k,z)
            t=x(j+(k-.5)*.22)
            f.line(t,y(0),t,y(z),c,1.3,k);f.dot(t,y(z),c,k)
    f.save(out)
def local(out):
    f=Chart('FigureS39')
    L='Local_checks/Results/'
    U=table(L+'bolt_profiles.csv')
    B=table(L+'bolt_peaks.csv')
    H=table(L+'weld_peaks.csv',direction='sector',spacing_deg='2.5',domain='full')
    for n,tag in enumerate(['main_04','side_59']):
        x,y=f.axes(n,[.65,10.35],[0,120],[1,3,5,7,9,10],[0,30,60,90,120],'Section along bolt','Fibre range (MPa)')
        f.key(40+n*266,14,[('45°',blue,0,49),('225°',purple,1,55)])
        for k,c in enumerate((blue,purple)):
            rows=sorted([v for v in U if v['bolt']==tag and v['layout_deg']==['45','225'][k]],key=lambda v:int(v['ordinal']))
            assert len(rows)==10
            f.series(x,y,list(range(1,11)),[float(v['fixed_range_MPa']) for v in rows],c,k)
        f.text(x(5.5),y(69 if n==0 else 103),['Main 04','Side 59'][n],9,ink,'middle',True)
        f.text(x(5.5),y(49 if n==0 else 81),['−142.5°','57.5°'][n],8.5,grey)
    x,y=f.axes(2,[-.55,3.55],[0,25],[0,1,2,3],[0,5,10,15,20,25],'Recovered moment','Peak damage (millionths)',['Full','Mean','Variation','Zero'])
    f.key(40,180,[('Main',blue,0,61),('Side',grey,1,60),('IIW sector',teal,2,70)])
    for k,c in enumerate([blue,grey]):
        for i,(u,a)in enumerate([('all','1.0'),('mean_only','1.0'),('variation_only','1.0'),('all','0.0')]):
            v,=[r for r in B if r['case']==u and r['bending_factor']==a and r['group']==('main','side')[k]and r['layout_deg']=='225']
            val=float(v['damage'])*1e6
            t=x(i+(.23*k-.115))
            f.line(t,y(0),t,y(val),c,1.25,k);f.dot(t,y(val),c,k)
    z,=[float(v['damage'])*1e6 for v in H if v['method']=='IIW' and v['layout_deg']=='225']
    f.line(x(-.55),y(z),x(3.55),y(z),teal,1.1,2)
    f.text(x(2.7),y(22),'225°',9,ink,'middle',True)
    x,y=f.axes(3,[-.02,1.12],[0,26],[0,.25,.5,.75,1],[0,5,10,15,20,25],'Applied fraction of bending stress','Peak damage (millionths)')
    f.key(302,180,[('Main',blue,0,58),('Side',grey,1,56),('IIW sector',teal,2,69)])
    for k,c in enumerate([blue,grey]):
        v=sorted([r for r in B if r['case']=='all' and r['layout_deg']=='225' and r['group']==('main','side')[k]],key=lambda r:float(r['bending_factor']))
        f.series(x,y,[float(a['bending_factor'])for a in v],[float(a['damage'])*1e6 for a in v],c,k)
    f.line(x(0),y(z),x(1.1),y(z),teal,1.1,2)
    f.text(x(.16),y(22),'225°',9,ink,'middle',True)
    f.save(out)
    f=Chart('FigureS40')
    x,y=f.axes(0,[-.39,2.39],[11.5,18.3],[0,1,2],[12,14,16,18],'Eligible weld stations','Peak damage (millionths)',['DNV','IIW common','IIW full'])
    f.key(44,14,[('45°',blue,0,60),('225°',purple,1,60)])
    for i,(met,domain) in enumerate([('DNV','common'),('IIW','common'),('IIW','full')]):
        q=[next(float(v['damage'])*1e6 for v in table(L+'weld_peaks.csv',layout_deg=k,method=met,spacing_deg=2.5,direction='sector',domain=domain))for k in [45,225]]
        f.line(x(i),y(q[0]),x(i),y(q[1]),grey,.8)
        for k,c in enumerate((blue,purple)):f.dot(x(i),y(q[k]),c,k,2.8)
    x,y=f.axes(1,[.8,6.2],[0,18],[1,2,3,4,5,6],[0,4,8,12,16],'Station along DB3 B+','Damage (millionths)')
    f.key(310,14,[('IIW',teal,0,61),('DNV',amber,1,65)])
    for k,met in enumerate(('IIW','DNV')):
        h=[v for v in table(L+'db3_profile.csv',layout_deg=225,spacing_deg=2.5,direction='sector',method=met)if int(v['station'])<=6]
        print(met,len(h))
        f.series(x,y,[int(a['station'])for a in h],[float(a['damage'])*1e6 for a in h],[teal,amber][k],k)
    f.text(x(5),y(15),'225°',9,ink,'middle',True)
    for n,layout in enumerate([45,225]):
        x,y=f.axes(n+2,[-5.2,5.2],[10,24],[-5,-2.5,0,2.5,5],[10,14,18,22],'Near-point stress change (%)','Damage (millionths)')
        f.key(32+n*266,180,[('Opposite',amber,0,69),('Same',teal,1,53),('Other weld',grey,2,83)])
        q=table('Local_checks/Mesh/db3_offset_test.csv',layout_deg=layout,spacing_deg=2.5)
        for k,sign in enumerate([-1,1]):
            s=sorted([r for r in q if abs((float(r['near_factor'])-1)*sign-float(r['far_factor'])+1)<1e-12],key=lambda r:float(r['near_factor']))
            assert len(s)==101
            f.series(x,y,[100*(float(a['near_factor'])-1)for a in s],[float(a['damage'])*1e6 for a in s],[amber,teal][k],k,15,1.9)
        v=float(q[0]['other_weld_damage'])*1e6
        f.line(x(-5),y(v),x(5),y(v),grey,1.1,2)
        f.text(x(-4.5),y(20.5),str(layout)+'°',9,ink,'start',True)
        if layout==225:
            v,=[float(r['damage'])*1e6 for r in B if r['group']=='main'and r['layout_deg']=='225'and r['case']=='all'and r['bending_factor']=='1.0']
            f.line(x(-5),y(v),x(5),y(v),blue,1.05,3)
            f.text(x(.85),y(v)+10,'Main 04',8.4,blue)
    f.save(out)


if __name__=='__main__':
    exposure(Path(sys.argv[1]))
    local(Path(sys.argv[1]))


