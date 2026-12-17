"""Draw the same path and glyph list to PDF and Windows Enhanced Metafile."""
from pathlib import Path
import sys,ctypes as c,json,os,math
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
for n,font in [('Times','times.ttf'),('TimesB','timesbd.ttf')]:
    pdfmetrics.registerFont(TTFont(n,str(Path(os.environ['WINDIR'])/'Fonts'/font)))
I=c.c_int
W=c.c_wchar_p
H=c.c_void_p
lib=c.WinDLL('gdi32',use_last_error=True)
def func(name,ret,*args):
    p=getattr(lib,name)
    p.argtypes=args;p.restype=ret
    return p
def col(s):return int.from_bytes(bytes.fromhex(s[1:]),'little')
def path(p,pattern):
    if not pattern:
        yield p
        return
    k=0
    rem=pattern[k]
    for (x,y),(u,v) in zip(p,p[1:]):
        dx,dy=u-x,v-y
        d=math.hypot(dx,dy)
        start=0.
        while start<d:
            amount=min(rem,d-start)
            if k%2==0:yield [(x+dx*a/d,y+dy*a/d)for a in [start,start+amount]]
            rem-=amount
            start+=amount
            if rem<1e-9:k=(k+1)%len(pattern);rem=pattern[k]
def graph(filename):
    w,h=536,334
    p=Canvas(str(filename.with_suffix('.pdf')),pagesize=(w,h),invariant=1)
    p.setTitle('Spatial preload and fatigue competition')
    p.setAuthor('')
    dest=filename.with_suffix('.emf')
    F=lambda x:round(x*2540/72)
    box=(I*4)(0,0,F(w),F(h))
    ctx=func('CreateEnhMetaFileW',H,H,W,H,W)(None,str(dest),box,None)
    assert ctx
    def gdi(n,*args):return func(n,I,H,*([I]*len(args)))(ctx,*args)
    S=lambda x:round(x*48)
    assert gdi('SetMapMode',8)
    X,Y=[round(gdi('GetDeviceCaps',n)*F(z)/100/gdi('GetDeviceCaps',k))for n,z,k in ((8,w,4),(10,h,6))]
    assert func('SetWindowExtEx',I,H,I,I,H)(ctx,S(w),S(h),None)
    assert func('SetViewportExtEx',I,H,I,I,H)(ctx,X,Y,None)
    sel=func('SelectObject',H,H,H);delete=func('DeleteObject',I,H)
    brush=func('CreateSolidBrush',H,I)
    font=func('CreateFontW',H,*([I]*13),W)
    pen=func('CreatePen',H,I,I,I)
    gdi('SetBkMode',1)
    def line(points,color,width):
        g=pen(0,S(width),col(color));old=sel(ctx,g)
        buf=(I*(2*len(points)))(*[S(j)for pt in points for j in pt])
        assert func('Polyline',I,H,H,I)(ctx,buf,len(points))
        sel(ctx,old);delete(g)
    def fill(points,color):
        b=brush(col(color));b0=sel(ctx,b)
        g=pen(0,1,col(color));p0=sel(ctx,g)
        buf=(I*(2*len(points)))(*[S(j)for pt in points for j in pt])
        assert func('Polygon',I,H,H,I)(ctx,buf,len(points))
        sel(ctx,b0);sel(ctx,p0);delete(b);delete(g)
    fill([(0,0),(w,0),(w,h),(0,h)],'#FFFFFF')
    p.setLineJoin(1)
    for row in json.loads(filename.read_text(encoding='utf-8')):
        if row[0]=='text':
            _,x,y,t,size,c1,a,bold,rot=row
            p.saveState();p.translate(x,h-y)
            if rot:p.rotate(90)
            face='TimesB' if bold else 'Times'
            p.setFont(face,size);p.setFillColor(HexColor(c1))
            [p.drawString,p.drawCentredString,p.drawRightString][['start','middle','end'].index(a)](0,0,t)
            p.restoreState()
            g=font(-S(size),0,900*rot,900*rot,700 if bold else 400,0,0,0,1,4,0,4,0,'Times New Roman')
            old=sel(ctx,g);gdi('SetTextAlign',24+{'middle':6,'start':0,'end':2}[a]);gdi('SetTextColor',col(c1))
            assert func('TextOutW',I,H,I,I,W,I)(ctx,S(x),S(y),t,len(t))
            sel(ctx,old);delete(g)
        elif row[0]=='line':
            _,points,c1,width,d=row
            dash=[[],[4,2],[1.4,2],[5,2,1,2]][d]
            p.setStrokeColor(HexColor(c1));p.setLineWidth(width);p.setDash(dash)
            a=p.beginPath();a.moveTo(points[0][0],h-points[0][1])
            for x,y in points[1:]:a.lineTo(x,h-y)
            p.drawPath(a);p.setDash()
            for sub in path(points,dash):line(sub,c1,width)
        else:
            _,x,y,c1,k,r=row
            if k==0:
                points=[(x+r*math.cos(i*math.pi/16),y+r*math.sin(i*math.pi/16)) for i in range(32)]
                p.setFillColor(HexColor(c1));p.circle(x,h-y,r,stroke=0,fill=1);fill(points,c1)
            else:
                offsets={1:[(-r,-r),(r,-r),(r,r),(-r,r)],2:[(0,-r*1.3),(1.2*r,r),(-1.2*r,r)],3:[(0,-1.3*r),(1.3*r,0),(0,1.3*r),(-1.3*r,0)]}[k]
                points=[(x+u,y+v)for u,v in offsets]
                p.setFillColor(HexColor('#ffffff'));p.setStrokeColor(HexColor(c1));p.setLineWidth(1)
                a=p.beginPath();a.moveTo(points[0][0],h-points[0][1])
                for x,y in points[1:]:a.lineTo(x,h-y)
                a.close();p.drawPath(a,fill=1,stroke=1)
                fill(points,'#ffffff');line(points+points[:1],c1,1)
    p.showPage();p.save()
    metafile=func('CloseEnhMetaFile',H,H)(ctx);assert metafile
    assert func('DeleteEnhMetaFile',I,H)(metafile)
if __name__=='__main__':
    for name in sys.argv[1:]:graph(Path(name))
