import os
"""Reconstruct the publication display from closed nodal extracts and literal load data."""
import csv
from fractions import Fraction
from hashlib import sha256
from html import escape
import json
import math
from pathlib import Path
import re
import runpy
import shutil
import struct
import subprocess
import tempfile
from xml.dom import minidom

HERE=Path(__file__).resolve().parent
S=HERE.parents[1]
A=S/"06_审查记录/abaqus"
ORIGINAL_FORCE=A/"continuation_20261115_165400_C96_regional_contact_location_nonidentifiability/C96_4_11_same_whole_surface_moment_distinct_regional_positions_verified.json"
LOAD_AUDIT=A/"continuation_20261112_054100_ONFull_actual_closure_cycle/My1516_ON_native_cross_leg_load_equality_and_plot_verified.json"
CROSS_SEMANTICS=S/"05_图表/Fine01_6_34接触合力与双侧保存残差_20261125"
PARTITION=S/"05_图表/upper_freebody_candidate_20261028"
FONT="Times New Roman"
INK="#142c40"
GREY="#607884"
GRID="#dde5eb"
BLUE="#0059A3"
ORANGE="#D15714"
PALETTE=["#e0e7ec","#bedcea","#8ec8df","#44a5ce","#1d78ad","#124574","#111e40"]
PALETTE_SHEAR=["#eaebee","#f7e4cb","#efc286","#d58950","#aa542e","#743747","#39253d"]
CHROME=Path(os.environ.get("CHROME_EXECUTABLE") or shutil.which("chrome") or str(Path(os.environ.get("PROGRAMFILES","C:/Program Files"))/"Google/Chrome/Application/chrome.exe"))

def ref(p):
    data=p.read_bytes()
    return dict(path=str(p),sha256=sha256(data).hexdigest(),bytes=len(data))

def signed_source(rec):
    p=Path(rec["path"])
    data=p.read_bytes()
    assert len(data)==rec["bytes"] and sha256(data).hexdigest()==rec["sha256"]
    return json.loads(data)

def t(x,y,s,size=8,weight=400,anchor="start",fill=INK,transform=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" {transform}>{escape(s)}</text>'

def ln(x1,y1,x2,y2,stroke=GRID,w=.45):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{w}"/>'

def box(x,y,w,h,color,stroke="none",rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}" stroke="{stroke}"/>'

def canvas(content,h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="{h/510.23622*180:.6f}mm" viewBox="0 0 510.23622 {h}" font-family="{FONT}">{box(0,0,510.23622,h,"#ffffff")}{"".join(content)}</svg>'

def svg_export(name, vector, height_pt, caption):
    base=HERE/name
    v=base.with_suffix(".svg")
    v.write_text(vector,encoding="utf-8")
    p=base.with_suffix(".pdf")
    page=base.with_suffix(".html")
    h=height_pt/510.23622*180
    style=(f"<meta charset=utf-8><style>@page{{size:180mm {h:.6f}mm;margin:0}}body{{margin:0}}"
           f"svg{{display:block;width:180mm;height:{h:.6f}mm}}</style>")
    page.write_text("<!doctype html>"+style+vector,encoding="utf-8")
    profile=Path(tempfile.mkdtemp(prefix="paper14_nodal_field_"))
    subprocess.run([str(CHROME),"--headless","--no-first-run","--disable-background-networking","--disable-sync",
      f"--user-data-dir={profile}","--no-pdf-header-footer",f"--print-to-pdf={p}",page.as_uri()],
      capture_output=True,timeout=58,check=True)
    b=p.read_bytes()
    assert b.startswith(b"%PDF") and not re.search(rb"/Subtype\s*/Image\b",b) and b"/FontFile" in b
    subprocess.run([shutil.which("pdftoppm"),"-r","330","-png","-singlefile",str(p),str(base)],capture_output=True,timeout=40,check=True)
    caption_p=base.with_suffix(".caption.md")
    caption_p.write_text(caption.rstrip()+"\n",encoding="utf-8")
    return [ref(f) for f in [v,p,base.with_suffix(".png"),caption_p]]

def triple(words):
    return tuple(struct.unpack(">f" if len(w)==8 else ">d",bytes.fromhex(w))[0] for w in words)

def position(src,uid):
    initial=triple(src["original_initial_API"][uid]["words_be"])
    shift=triple(src["original_U"][uid]["words_be"])
    return tuple(float(Fraction(a)+Fraction(b)) for a,b in zip(initial,shift))

def space():
    certificate=json.loads(ORIGINAL_FORCE.read_bytes())
    sources=certificate["validated_sources"]
    loads=signed_source(sources["force_words"])
    geometry=signed_source(sources["geometry_and_history_words"])
    assert len(loads["own_frame"])==2 and loads["own_frame"]==geometry["own_frame"]==[4,11]
    matching_keys=("native_path","bytes","sha256","file_id_128_hex")
    assert all(loads["original_file"][k]==geometry["original_file"][k] for k in matching_keys)
    assert loads["own_original_times"]==geometry["own_original_times"]
    assert geometry["force_source"]["sha256"]==sources["force_words"]["sha256"]
    sides={"TZ0913-2":"Main surface","TZ0913-2-RAD-2":"Secondary surface"}
    channels={}
    for var,field in loads["fields"].items():
        channels[var]={}
        for r in field["rows"]:
            k=(r["instance"],r["node"])
            assert k not in channels[var] and r["position"]=="NODAL" and r["basis"] is None
            native=triple(r["words_be"])
            assert all(x.hex()==float.fromhex(y).hex() for x,y in zip(native,r["getter_promoted_hex"]))
            channels[var][k]=(native,r["words_be"])
    assert channels["CNORMF"].keys()==channels["CSHEARF"].keys() and len(channels["CNORMF"])==10716
    rows={key:[] for key in sides}
    out=HERE/"nodal_force_exact_source_and_display.csv"
    with out.open("w",encoding="utf8",newline="") as stream:
        w=csv.writer(stream)
        w.writerow(["surface","node","x_mm","y_mm","z_mm","CNORMF_Z_magnitude_N","CSHEARF_XY_magnitude_N",
          "normal_X_hex","normal_Y_hex","normal_Z_hex","shear_X_hex","shear_Y_hex","shear_Z_hex","initial_coordinate_words","displacement_words"])
        for (inst,node),(normal,normal_raw) in sorted(channels["CNORMF"].items()):
            cg=geometry["coordinates"][inst]
            assert cg["COORD_present_count"]==0 and cg["original_U_count"]==5358 and str(node) in cg["original_U"]
            x,y,z=position(cg,str(node))
            shear,raw=channels["CSHEARF"][(inst,node)]
            val=(x,y,abs(normal[2]),math.hypot(shear[0],shear[1]))
            rows[inst].append(val)
            w.writerow([sides[inst],node,x,y,z,val[2],val[3],*normal_raw,*raw,
                " ".join(cg["original_initial_API"][str(node)]["words_be"]),
                " ".join(cg["original_U"][str(node)]["words_be"])])
    assert all(len(a)==5358 for a in rows.values())
    content=[]
    widths=174
    limits=[-800,-400,0,400,800]
    breaks0=[0,500,1000,2000,3500,5500,7500]
    breaks1=[0,1,2.5,5,10,20,35]
    styles=[(breaks0,PALETTE,"|Normal force Z| (N)"),(breaks1,PALETTE_SHEAR,"In-plane shear force (N)")]
    count=0
    for col,(inst,title) in enumerate(sides.items()):
        gx=48+243*col
        content.append(t(gx+widths/2,14,title,9,600,"middle"))
        for tier,(bounds,palette,axis) in enumerate(styles):
            gy=30+219*tier
            index=tier*2+col
            left_grid=gx
            content.append(t(gx-5,gy-6,f"({chr(97+index)})",10,700))
            content.append(box(gx,gy,widths,widths,"#f7fafc",GRID))
            coord=lambda v: (v+800)*widths/1600
            def vcoord(v): return (800-v)*widths/1600
            for lt in limits:
                u,v=gx+coord(lt),gy+vcoord(lt)
                content.extend([ln(u,gy,u,gy+widths),ln(gx,v,gx+widths,v),t(u,gy+widths+13,str(lt),8,400,"middle")])
                if col==0:
                    content.append(t(gx-6,v+2.5,str(lt),8,400,"end"))
            if col==0:
                cy=gy+widths/2
                content.append(t(gx-35,cy,"Y (mm)",8,400,"middle",transform=f'transform="rotate(-90 {gx-35} {cy})"'))
            content.append(t(gx+widths/2,gy+widths+25,"X (mm)",8,400,"middle"))
            mark=[]
            points=sorted(rows[inst],key=lambda a:a[tier+2])
            assert max(p[tier+2] for p in points)<=bounds[-1]
            for x,y,*values in points:
                assert -800<x<800 and -800<y<800
                val=values[tier]
                binid=0 if val==0 else 1+sum(v<val for v in bounds[1:-1])
                assert binid<len(palette)
                mark.append(f'<circle cx="{gx+coord(x):.5f}" cy="{gy+vcoord(y):.5f}" r=".58" fill="{palette[binid]}"/>')
            count+=len(mark)
            content.append("".join(mark))
    for i,(bounds,pal,key) in enumerate(styles):
        x=45+242*i; y=467
        content.append(t(x,y,key,8.3,600))
        content.append(box(x,y+7,12,8,pal[0]))
        content.append(t(x+6,y+25,"Zero",7.2,400,"middle"))
        L=x+19
        width=28.9
        for k in range(6):
            content.append(box(L+width*k,y+7,width,8,pal[k+1]))
        for k,bn in enumerate(bounds):
            content.append(t(L+width*k,y+25,str(bn),7.5,400,"middle"))
    rendered=canvas(content,503)
    doc=minidom.parseString(rendered)
    assert len(doc.getElementsByTagName("circle"))==count==21432
    caption="""# Nodal contact-force fields after installation

(a, b) Magnitudes of the global Z component of nodal normal force on the main and secondary contact surfaces. (c, d) In-plane magnitudes of the nodal shear-force vectors on the same surfaces. Each panel plots all 5,358 original node addresses in the accepted end-of-installation frame (step 4, increment 11). Coordinates are the archived initial positions plus the saved nodal displacement at its original scale. Each row uses a common set of force intervals for its two surfaces. Pale isolated markers correspond to exact zero. Forces are reported per saved node in N."""
    outputs=svg_export("Fig_nodal_contact_force_fields",rendered,503,caption)
    return {"case":"end of installation","force_extraction":sources["force_words"],"geometry_extraction":sources["geometry_and_history_words"],
            "raw_carrier":loads["original_file"],"node_addresses_per_surface":5358,"plotted_nodes":count,
            "own_clock_words":loads["own_original_times"],"outputs":outputs,"compact_raw_words":ref(out)}

def alias():
    p=json.loads(LOAD_AUDIT.read_bytes())
    assert p["cross_leg_pairs_tested"]==25336 and p["accepted_service_keys"]==264
    assert p["all_30_DAT_intervals_overlap"]==[[[5,46],[7,86]]]
    assert not p["all_30_native_exact_values_equal"] and not p["all_30_literal_D22_words_equal"]
    ds=p["printed_overlap_pair_native_disagreements"]
    assert len(ds)==4
    raw_output=HERE/"cross_segment_exact_load_differences.csv"
    with raw_output.open("w",encoding="utf-8",newline="") as stream:
        w=csv.DictWriter(stream,fieldnames=list(ds[0]))
        w.writeheader()
        w.writerows(ds)
    c=[t(13,17,"(a)",10,700),t(252,17,"(b)",10,700)]
    case=[("Between-segment pairs","25,336"),("All printed intervals overlap","1"),("All 30 original values equal","0")]
    for i,(label,val) in enumerate(case):
        y=48+49*i
        c.extend([box(14,y-12,208,31,["#eef6fa","#f7f1e9","#edf2f5"][i],GRID,3),
                  t(24,y+7,label,8.8,400),t(209,y+7,val,12,700,"end")])
        if i<2:
            c.append(t(117,y+31,"↓",14,400,"middle"))
    left,right=285,485
    pos=lambda power:left+(power+10)*(right-left)/2
    for k in [-10,-9,-8]:
        x=pos(k)
        c.extend([ln(x,36,x,161),t(x,175,"10"+str(k).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹")),8,400,"middle")])
    c.append(ln(left,161,right,161,INK,.65))
    c.append(t((left+right)/2,191,"Absolute local moment difference (N·mm)",8,400,"middle"))
    for i,row in enumerate(ds):
        value=Fraction(row["left_minus_right_exact"])
        x=pos(math.log10(abs(float(value))))
        y=51+29*i
        label=f"{row['owner']} / {row['component']}"
        c.extend([ln(left,y,right,y),t(left-7,y+2.6,label,8,400,"end"),
                  f'<circle cx="{x}" cy="{y}" r="3.1" fill="{BLUE if value>0 else ORANGE}"/>',
                  t(x+(-7 if x+8>right else 7),y+2.6,"+" if value>0 else "−",9,600,"end" if x+8>right else "start")])
    caption="""# Exact equality of applied loads across different segments

(a) Screening of 25,336 between-segment pairs from 264 accepted service states. One pair had overlapping printed intervals for all 30 local applied-force and moment components. Zero pairs matched on all original stored values. (b) Absolute differences for the four unequal components of the overlapping pair at (5, 46) and (7, 86), given as step and increment. Row labels identify the load point and moment component, and the signs denote earlier minus later values. The other 26 components agree exactly."""
    out=svg_export("Fig_cross_segment_exact_applied_loads",canvas(c,206),206,caption)
    return {"audit":ref(LOAD_AUDIT),"source_csv_in_archive":p["table"],"display_exact_words":ref(raw_output),"outputs":out}

def force_balance():
    origin=CROSS_SEMANTICS/"Fine01_6_34_contact_force_components.svg"
    svg=minidom.parseString(origin.read_bytes())
    r=svg.documentElement
    ns="http://www.w3.org/2000/svg"
    def txt(n):
        return n.data if n.nodeType in (n.TEXT_NODE,n.CDATA_SECTION_NODE) else ''.join(txt(x) for x in n.childNodes)
    remove={"(a)","(b)","Global X","Global Y","Global Z","Contact-force components at the selected load state",
      "FLS and reversed FLX resultants","Whiskers: conditional representation intervals for FLS and the paired residual.",
      "Residual axes use independent scales."}
    seen=set()
    for n in list(r.getElementsByTagNameNS(ns,"text")):
        line=' '.join(txt(n).split())
        if line in remove:
            n.parentNode.removeChild(n)
            seen.add(line)
    assert seen==remove
    for j,(x,y) in enumerate([(39,66),(207,66),(374,66),(39,176),(207,176),(374,176)]):
        node=svg.createElementNS(ns,"text")
        for k,v in {"x":x,"y":y,"font-size":10,"font-weight":700,"fill":INK,"font-family":FONT}.items():
            node.setAttribute(k,str(v))
        node.appendChild(svg.createTextNode(f"({chr(97+j)})"))
        r.appendChild(node)
    r.setAttribute("viewBox","0 36 511.2 252")
    r.setAttribute("width","180mm")
    r.setAttribute("height",f"{252/510.23622*180:.6f}mm")
    c="""# Balance of the two saved contact-force fields

(a–c) Global X, Y and Z components of the summed forces on the main contact surface and the sign-reversed summed forces on the secondary surface at accepted service step 6, increment 34. Each group gives the normal, shear and total forces. (d–f) Corresponding signed residuals, main plus secondary, on separate scales. Each sum uses the original 5,358 nodal values per surface. Whiskers enclose the conditional stored-number intervals for main-surface forces and paired residuals. The nine residual centres are nonzero and their intervals include zero."""
    data=CROSS_SEMANTICS/"Fine01_6_34_contact_force_components.csv"
    with data.open("r",encoding="utf-8-sig",newline="") as s:
        rows=list(csv.DictReader(s))
    assert len(rows)==9 and all(Fraction(x["residual_cell_low_exact_N"])<=0<=Fraction(x["residual_cell_high_exact_N"]) and Fraction(x["paired_residual_exact_N"]) for x in rows)
    outputs=svg_export("Fig_contact_force_balance","".join([r.toxml()]),252,c)
    return {"source_svg":ref(origin),"source_data":ref(data),"outputs":outputs}

if __name__=="__main__":
    gate=runpy.run_path(str(A/"continuation_20261112_C96_engineering_dual_postclose/stage3_parallel_memory_85_current.py"))["observe"]("Existing accepted contact node words and saved load equality figure")
    assert gate["passed"]
    r={"startup":gate,"space":space(),"alias":alias(),"force_balance":force_balance(),"new_finite_element_calculation":False}
    (HERE/"source_and_display_verification.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf8")

