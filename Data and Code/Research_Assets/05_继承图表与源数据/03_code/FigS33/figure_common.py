
from collections import Counter
from csv import DictReader, DictWriter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import io
import json
import math
import struct
import xml.etree.ElementTree as ET

SOURCE_ROOT=Path(__file__).resolve().parent
SOURCES=json.loads((SOURCE_ROOT/"scientific_source_pins.json").read_bytes())
INK="#172533"
GRAY="#5E6A72"
LIGHT="#A6AFB2"
BLUE="#005C98"
GREEN="#007660"
ORANGE="#C05A21"
GRID="#DDE2E4"

def descriptor(path,body=None):
    body=path.read_bytes() if body is None else body
    return {"path":str(path),"bytes":len(body),"sha256":sha256(body).hexdigest()}

class FigureBatch:
    def __init__(self,folder):
        from matplotlib import rcParams
        from matplotlib.font_manager import findfont
        self.folder=folder
        self.sources={}
        self.figures=[]
        self.data_dir=folder/"source_data"
        self.data_dir.mkdir()
        self.times_new_roman=findfont("Times New Roman",fallback_to_default=False)
        rcParams.update({
            "font.family":"Times New Roman","font.size":8,"axes.labelsize":8,
            "xtick.labelsize":8,"ytick.labelsize":8,"legend.fontsize":8,
            "svg.fonttype":"none","pdf.fonttype":42,"ps.fonttype":42,
            "svg.hashsalt":"numerical_paper_shared_180mm","axes.unicode_minus":False,
            "axes.edgecolor":INK,"axes.labelcolor":INK,"text.color":INK,
            "xtick.color":INK,"ytick.color":INK,"axes.linewidth":.62,
            "lines.linewidth":.91,"figure.facecolor":"white","savefig.facecolor":"white"
        })

    def read(self,key):
        if key not in self.sources:
            p=Path(SOURCES[key]["path"]).resolve(strict=True)
            assert p.as_posix()==SOURCES[key]["path"] and p.stat().st_size<=200000
            body=p.read_bytes()
            a=descriptor(p,body)
            assert (a["bytes"],a["sha256"])==(SOURCES[key]["bytes"],SOURCES[key]["sha256"])
            out=self.data_dir/f"{key}_{p.name}"
            with out.open("xb") as f:
                f.write(body)
            b=descriptor(out)
            assert a["sha256"]==b["sha256"]
            self.sources[key]={"original":a,"byte_copy":b}
            return body
        return Path(self.sources[key]["byte_copy"]["path"]).read_bytes()

    def csv(self,key):
        return list(DictReader(io.StringIO(self.read(key).decode("utf-8-sig"))))

    def json(self,key):
        return json.loads(self.read(key))

    def publish(self,figure,stem,panels,rows,notes):
        assert rows and all(list(r)==list(rows[0]) for r in rows)
        table=self.data_dir/(stem+"_plot_data.csv")
        with table.open("x",encoding="utf-8",newline="") as f:
            w=DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        with table.open(encoding="utf-8",newline="") as f:
            assert list(DictReader(f))==[{k:str(v) for k,v in r.items()} for r in rows]
        import matplotlib.pyplot as plt
        outputs=[]
        for ext in ("svg","pdf","png"):
            p=self.folder/(stem+"."+ext)
            args={"dpi":320} if ext=="png" else {}
            if ext=="pdf":
                args["metadata"]={"Title":None,"CreationDate":None,"ModDate":None}
            elif ext=="svg":
                args["metadata"]={"Date":None}
            figure.savefig(p,**args)
            outputs.append(descriptor(p))
        plt.close(figure)
        node=ET.parse(self.folder/(stem+".svg")).getroot()
        ns="{http://www.w3.org/2000/svg}"
        texts=["".join(e.itertext()).strip() for e in node.iter(ns+"text")]
        assert set(f"({letter})" for letter in "abcd"[:panels])<=set(texts)
        assert not list(node.iter(ns+"image"))
        assert all("Times New Roman" in e.attrib.get("style","") for e in node.iter(ns+"text"))
        assert all(word not in "\n".join(texts) for word in
                   ("Screen03","Screen04","Fine01","Own68","FullMarks","R07","R88","R81","R58","B1","B2"))
        self.figures.append(dict(stem=stem,panels=panels,outputs=outputs,derived_plot_data=descriptor(table),
            svg_native_text=len(texts),embedded_rasters=0,exact_coordinate_checks=notes))

def figure(height):
    import matplotlib.pyplot as plt
    return plt.figure(figsize=(180/25.4,height/25.4))

def axis(fig,place,panel,grid="y"):
    ax=fig.add_axes(place)
    ax.spines[["top","right"]].set_visible(False)
    ax.tick_params(direction="out",length=2.7,width=.62)
    if grid:
        ax.grid(axis=grid,color=GRID,linewidth=.45)
        ax.set_axisbelow(True)
    ax.text(0,1.045,f"({panel})",transform=ax.transAxes,ha="left",va="bottom",fontsize=10,fontweight="bold")
    return ax

def panels2(height=88):
    f=figure(height)
    return f,axis(f,[.12,.21,.355,.60],"a"),axis(f,[.62,.21,.355,.60],"b")

def same_numeric(a,b):
    assert len(a)==len(b)
    assert all(struct.pack(">d",x)==struct.pack(">d",y) for x,y in zip(a,b))

def checked_line(ax,x,y,*args,**style):
    obj,=ax.plot(x,y,*args,**style)
    same_numeric(list(obj.get_xdata()),list(x))
    same_numeric(list(obj.get_ydata()),list(y))
    return obj

def fraction(value):
    return float(Fraction(value))

def clean_ticks(ax):
    from matplotlib.ticker import MaxNLocator
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.yaxis.set_major_locator(MaxNLocator(5))

