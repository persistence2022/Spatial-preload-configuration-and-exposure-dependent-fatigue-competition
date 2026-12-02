import os
"""Keep original SVG mark geometry while restyling panel identifiers for formal figures."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from xml.dom import minidom

HERE=Path(__file__).resolve().parent
ORIG=HERE.parent/"mechanics"
SVG="http://www.w3.org/2000/svg"
CHROME=Path(os.environ.get("CHROME_EXECUTABLE") or shutil.which("chrome") or str(Path(os.environ.get("PROGRAMFILES","C:/Program Files"))/"Google/Chrome/Application/chrome.exe"))
SPECS=[
 ("Fig18_contact_path_sampling","Supp_contact_path_sampling",[(40,46),(296,46),(40,265),(296,265)]),
 ("Fig19_group_stability_and_local_deviations","Supp_numerical_resolution_and_local_deviations",[(43,42),(298,42),(43,317),(298,317)]),
]
def digest(path):
 payload=path.read_bytes()
 return {"path":str(path),"bytes":len(payload),"sha256":hashlib.sha256(payload).hexdigest()}
def text(node):
 if node.nodeType in (node.TEXT_NODE,node.CDATA_SECTION_NODE):
  return node.data
 return "".join(text(x) for x in node.childNodes)
def marks(root):
 return [(n.localName,tuple(sorted((a.name,a.value) for a in n.attributes.values())))
         for n in root.getElementsByTagNameNS(SVG,"*") if n.localName not in ("text","tspan")]
def build(input_name,name,labels):
 short=input_name.split("_")[0]
 orig=ORIG/(input_name+".svg")
 evidence=ORIG/(short+"_caption_and_evidence.json")
 doc=json.loads(evidence.read_bytes())
 raw=orig.read_bytes()
 assert b"<!ENTITY" not in raw
 svg=minidom.parseString(raw)
 root=svg.documentElement
 initial=marks(root)
 assert not root.getElementsByTagNameNS(SVG,"image")
 seen=[]
 for node in list(root.getElementsByTagNameNS(SVG,"text")):
  old=" ".join(text(node).split())
  if re.match(r"^\([a-d]\) ",old):
   seen.append(old[:3])
   node.parentNode.removeChild(node)
 assert sorted(seen)==["(a)","(b)","(c)","(d)"]
 root.setAttribute("font-family","Times New Roman")
 _,_,w,h=map(float,root.getAttribute("viewBox").split())
 height=180*h/w
 root.setAttribute("width","180mm")
 root.setAttribute("height",f"{height:.7f}mm")
 for i,(x,y) in enumerate(labels):
  n=svg.createElementNS(SVG,"text")
  for k,v in (("x",x),("y",y),("fill","#172733"),("font-size",9),("font-weight",700),("font-family","Times New Roman")):
   n.setAttribute(k,str(v))
  n.appendChild(svg.createTextNode(f"({chr(97+i)})"))
  root.appendChild(n)
 assert marks(root)==initial
 out=HERE/name
 vector=out.with_suffix(".svg")
 vector.write_bytes(svg.toxml(encoding="utf-8"))
 pdf=out.with_suffix(".pdf")
 png=out.with_suffix(".png")
 page=out.with_suffix(".html")
 page.write_text(f"<!doctype html><meta charset='utf-8'><style>@page{{size:180mm {height:.7f}mm;margin:0}}body{{margin:0}}svg{{display:block}}</style>"+root.toxml(),encoding="utf-8")
 prof=Path(tempfile.mkdtemp(prefix="paper14_contact_sampling_"))
 subprocess.run([str(CHROME),"--headless","--disable-background-networking","--disable-component-update",
  f"--user-data-dir={prof}","--no-pdf-header-footer",f"--print-to-pdf={pdf}",page.as_uri()],
  capture_output=True,check=True,timeout=35)
 b=pdf.read_bytes()
 assert b.startswith(b"%PDF") and not re.search(rb"/Subtype\s*/Image\b",b)
 subprocess.run([shutil.which("pdftoppm"),"-scale-to","1800","-singlefile","-png",str(pdf),str(out)],
                capture_output=True,check=True,timeout=40)
 cap=out.with_suffix(".caption.md")
 body=re.sub(r"^Figure \d+\.\s*","",doc["caption_en"])
 header,body=body.split(". (a",1)
 cap.write_text(f"# {header}\n\n(a{body}\n",encoding="utf-8")
 return dict(original=digest(orig),original_scientific_caption_record=digest(evidence),
  retained_nontext_objects=len(initial),outputs=[digest(f) for f in (vector,pdf,png,cap)])
if __name__=="__main__":
 import runpy
 mem=HERE.parents[1]/"06_审查记录/abaqus/continuation_20261112_C96_engineering_dual_postclose/stage3_parallel_memory_85_current.py"
 policy=runpy.run_path(str(mem))["observe"]("Formal sampling and pointwise sensitivity reference graphics")
 assert policy["passed"]
 values=[build(*spec) for spec in SPECS]
 (HERE/"figure_export_review.json").write_text(json.dumps({"results":values,"physical_memory_start":policy,"new_finite_element_job":False},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

