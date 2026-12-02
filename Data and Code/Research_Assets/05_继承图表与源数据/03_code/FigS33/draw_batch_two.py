
from collections import Counter
from fractions import Fraction
import math
import struct

from figure_common import (BLUE, GRAY, GREEN, GRID, INK, LIGHT, ORANGE,
    axis, checked_line, figure, fraction, panels2, same_numeric)

def draw_rotations(batch):
    pose=batch.json("rotation_pose")
    torque=batch.json("rotation_arm")
    assert pose["accepted"] and all(pose["rows"][i]["all_words_equal"] for i in (0,1,5,6))
    labels=["Start","Shift","First turn","Both turns","Undo second","Undo first","Return"]
    y=[fraction(v["Linf_observed_gap"]) for v in pose["rows"]]
    assert len(y)==7 and y[3]==2.0449704142011846
    assert Fraction(torque["observed_YX_minus_XY_root_delta_exact"]["RF1"])==0
    f=figure(124)
    a=axis(f,[.115,.61,.849,.263],"a")
    b=axis(f,[.115,.15,.849,.309],"b")
    checked_line(a,list(range(7)),y,"-o",color=BLUE,mfc="white",ms=4.9)
    a.set_xticks(range(7),labels)
    a.set_ylim(-.10,4.15)
    a.set_ylabel("Maximum displacement\ncomponent difference (mm)")
    a.set_xlabel("Matched loading phase")
    ys=[]
    rows=[]
    for i,e in enumerate(pose["rows"]):
        rows.append(dict(panel="pose",phase=labels[i],rotation_order="X then Y minus Y then X",
                    response="maximum displacement component difference",
                    exact=e["Linf_observed_gap"],units="mm"))
    for j,code in enumerate(("XY","YX")):
        source=torque["original_HOLD_comparison"][code]
        assert abs(Fraction(source["HOLD_channels"]["CF1"]["original_delta"])-Fraction(1,8))<Fraction(1,10**15)
        n=["X then Y","Y then X"][j]
        arms=[fraction(v) for v in source["current_arm_exact"]]
        vals=[fraction(source["HOLD_channels"][m]["original_delta"]) for m in ("RM2","RM3")]
        ys.append(vals)
        coll=BLUE if j==0 else GRAY
        obj=b.bar([0+(-.16 if j==0 else .16),1+(-.16 if j==0 else .16)],vals,.28,color=coll,label=n)
        same_numeric([bar.get_height() for bar in obj],vals)
        for m, v in zip(("RM2","RM3"),vals):
            rows.append(dict(panel="moment",phase="Hold after both turns",rotation_order=n,response=m,
                      exact=source["HOLD_channels"][m]["original_delta"],units="N mm"))
        for comp, xx in zip("XYZ",source["current_arm_exact"]):
            rows.append(dict(panel="reference",phase="Hold after both turns",rotation_order=n,response="Arm "+comp,
                       exact=xx,units="mm"))
    assert abs((ys[1][1]-ys[0][1])-.03550295857988166)<1e-13
    b.axhline(0,color=INK,linewidth=.55)
    b.set_xticks([0,1],["Second moment component","Third moment component"])
    b.set_xlim(-.55,1.55)
    b.set_ylim(-.132,.027)
    b.set_ylabel("Incremental moment (N mm)")
    b.legend(ncol=2,frameon=False,loc="upper right",borderaxespad=.17)
    batch.publish(f,"S30_rotation_order_and_moment_arm",2,rows,
                  dict(observed_phase_differences=7,observed_moment_values=4,exact_moment_arms=6))

def draw_first_installation(batch):
    x=batch.json("contact_checks")
    values=x["moment_residual_ratio"]
    assert len(values)==51 and not any(v<=.02 for v in values)
    for a,w in zip(values,x["moment_residual_ratio_hex"]):
        assert struct.pack(">d",a).hex()==w
    assert x["no_accepted_increment"]
    assert [v["printed_checks"] for v in x["attempt_summaries"]]==[11,10,10,8,12]
    f,a,b=panels2(102)
    attempts=x["attempt"]
    sequence=x["ordinal"]
    rows=[]
    for n in range(1,6):
        keep=[j for j,i in enumerate(attempts) if i==n]
        xx=[sequence[j] for j in keep]
        yy=[values[j] for j in keep]
        checked_line(a,xx,yy,"o",color=BLUE,ms=3,mfc="white")
        if n>1:
            a.axvline(xx[0]-.5,color=GRID,lw=.75)
        for j,u,v in zip(keep,xx,yy):
            rows.append(dict(panel="ratio",attempt=n,check_ordinal=u,quantity="moment ratio",
                             reported_value=v,exact_word=x["moment_residual_ratio_hex"][j]))
        measures=[("Printed checks",len(keep)),("Contact within",sum(x["contact_within"][j] for j in keep)),
                  ("Force zero",sum(x["force_zero"][j] for j in keep))]
        for i,(label,val) in enumerate(measures):
            style=["o","s","^"][i]
            clr=[GRAY,ORANGE,BLUE][i]
            checked_line(b,[n+.18*(i-1)],[val],style,color=clr,mfc="white",ms=5,mew=.9)
            rows.append(dict(panel="flags",attempt=n,check_ordinal="",quantity=label,
                             reported_value=val,exact_word=""))
    a.axhline(.02,color=GRAY,ls=":",lw=.77)
    a.set_yscale("log")
    a.set_yticks([.01,.1,1,10,100],["0.01","0.1","1","10","100"])
    a.set_ylim(.009,135);a.set_xlim(-1,53)
    a.set_xticks([0,10,20,30,40,50])
    a.set_xlabel("Printed check ordinal")
    a.set_ylabel("Moment residual / printed average")
    a.text(.4,.105,"0.02 comparison level",fontsize=8,transform=a.transAxes,color=GRAY)
    b.set_xlim(.5,5.5);b.set_xticks(range(1,6))
    b.set_ylim(-.68,13);b.set_yticks([0,3,6,9,12])
    b.set_xlabel("Trial attempt")
    b.set_ylabel("Number of printed checks")
    for i,(label,sty) in enumerate(zip(("Checks","Contact within","Force zero"),("o","s","^"))):
        b.plot([],[],sty,mfc="white",color=[GRAY,ORANGE,BLUE][i],label=label,ms=4)
    b.legend(ncol=1,frameon=False,loc="upper left",bbox_to_anchor=(.06,.70),handletextpad=.35,borderaxespad=0)
    batch.publish(f,"S31_initial_installation_equilibrium_checks",2,rows,
                  dict(source_check_ratios_binary64_verified=51,separate_flag_counts=15))

def draw_q1(batch):
    stress=batch.csv("q1_stress")
    geo=batch.json("q1_geometry")
    assert geo["normal_observations_checked"]==16 and len(stress)==32
    assert geo["geometric_angles_are_not_material_triad_or_stress_projection"]
    assert geo["tangent_line_definition"].startswith("For each unchanged original")
    g={(tuple(r["key"]),r["offset_fraction_t"]):r["normal_angle_microradians"] for r in geo["observations"]}
    colors=[GREEN,BLUE,GRAY,"#559982"]
    marks=["o","^","s","D"]
    exact={}
    for v in stress:
        t=struct.unpack(">d",bytes.fromhex(v["fraction_t_word"]))[0]
        observed=struct.unpack(">d",bytes.fromhex(v["display_word"]))[0]
        assert float(v["display_decimal17"])==observed and fraction(v["value_exact"])==observed
        key=(int(v["step"]),int(v["native_increment"]))
        exact[(v["panel"],key,t)]=(v["value_exact"],observed)
        assert (key,t) in g
    keys=sorted(set(k for k,t in g))
    offs=sorted(set(t for k,t in g))
    assert keys==[(5,2126),(6,82),(7,82),(8,2126)] and offs==[.4,.5,1,1.5]
    f=figure(123)
    a=axis(f,[.12,.59,.35,.27],"a")
    b=axis(f,[.62,.59,.35,.27],"b")
    c=axis(f,[.12,.14,.85,.26],"c")
    rows=[]
    for i,key in enumerate(keys):
        label=f"{key[0]}/{key[1]}"
        sequences=[[g[key,t] for t in offs],
                   [exact["conormal",key,t][1] for t in offs],
                   [exact["difference",key,t][1] for t in offs]]
        for ax,y in zip((a,b,c),sequences):
            checked_line(ax,offs,y,"-"+marks[i],color=colors[i],mfc="white",ms=3.5,label=label)
        for j,t in enumerate(offs):
            for q,u,h in (("Normal rotation","microradian",None),("Co-normal stress","MPa","conormal"),
                          ("Co-normal minus pushed-line stress","MPa","difference")):
                z=g[key,t] if h is None else exact[h,key,t][1]
                rows.append(dict(step=key[0],increment=key[1],offset_ratio=t,quantity=q,unit=u,
                           numeric_value=repr(z),exact_expression="" if h is None else exact[h,key,t][0],
                           displayed_word=struct.pack(">d",z).hex()))
    for ax in (a,b,c):
        ax.set_xlim(.33,1.56);ax.set_xticks(offs,["0.4","0.5","1.0","1.5"])
        ax.set_xlabel("Registered offset / thickness")
    a.set_ylabel("Geometric normal rotation (µrad)")
    b.set_ylabel("Co-normal stress (MPa)")
    c.set_ylabel("Direction-only stress difference (MPa)")
    c.set_yticks([-0.00014,-.00010,-.00006,-.00002],["-0.00014","-0.00010","-0.00006","-0.00002"])
    ha,la=a.get_legend_handles_labels()
    f.legend(ha,la,frameon=False,ncol=4,loc="upper center",bbox_to_anchor=(.58,.985),
             title="Step / increment",columnspacing=1,handletextpad=.4,borderaxespad=.05)
    assert len(rows)==48
    batch.publish(f,"S32_registered_toe_geometry_and_projection",3,rows,
                  dict(geometric_normals=16,projected_stress_values=32,
                       geometry_matches_stress_offsets_and_original_frames=True))

def draw_chords(batch):
    all_records=batch.csv("chord")
    steps=sorted({(int(r["step"]),int(r["increment"])) for r in all_records})
    assert steps==[(5,46),(6,405),(7,405),(8,46)] and len(all_records)==1536
    model_keys=["fixed_normal_1","scalar_1","fixed_normal_-1","scalar_-1"]
    model_names=["Fixed normal (+)","Scalar (+)","Fixed normal (-)","Scalar (-)"]
    step_names=[f"{s}/{i}" for s,i in steps]
    f=figure(132)
    a=axis(f,[.325,.61,.626,.26],"a",None)
    b=axis(f,[.155,.14,.796,.31],"b")
    rows=[]
    for l,m in enumerate(model_keys):
        for i,step in enumerate(steps):
            own=[x for x in all_records if (int(x["step"]),int(x["increment"]))==step and x["formula"]==m]
            assert len(own)==96
            keep=sum(x["intersects"]=="True" for x in own)
            vals=[abs(float(x["center_delta_mm"])) for x in own]
            assert min(vals)>0
            color=GREEN if keep==96 else BLUE if keep else GRAY
            a.text(i,l,str(keep),ha="center",va="center",color=color,
                   fontweight="bold" if keep else "normal")
            rows.append(dict(model=model_names[l],step=step[0],increment=step[1],cuts=len(own),
                           closed_intersections=keep,min_abs_center_mm=min(vals),max_abs_center_mm=max(vals)))
            if l<2:
                col=[BLUE,GRAY][l]
                pos=i+.15*(2*l-1)
                checked_line(b,[pos,pos],[min(vals),max(vals)],"-o",color=col,mfc="white",ms=3.4,lw=.9)
    fixed=[q for q in all_records if q["formula"]=="fixed_normal_1" and q["intersects"]=="False"]
    assert len(fixed)==1 and fixed[0]["step"]=="5" and fixed[0]["increment"]=="46"
    assert sum(x["closed_intersections"] for x in rows)==383
    exceptional=abs(float(fixed[0]["center_delta_mm"]))
    checked_line(b,[-.15],[exceptional],"D",color=INK,mfc=INK,ms=4.8)
    a.set_xlim(-.53,3.55); a.set_ylim(3.55,-.58)
    a.set_yticks(range(4),model_names);a.set_xticks(range(4),step_names)
    a.tick_params(bottom=False,left=False,length=0)
    a.spines[["left","bottom"]].set_visible(False)
    a.set_xlabel("Step / increment")
    a.text(0.,1.02,"Cuts with intersecting intervals (out of 96)",
           transform=a.transAxes,ha="left",va="top",fontsize=8)
    b.set_xlim(-.46,3.46);b.set_xticks(range(4),step_names)
    b.set_xlabel("Step / increment")
    b.set_ylabel("Absolute centre difference (mm)")
    b.set_yscale("log")
    b.set_yticks([1e-17,1e-14,1e-11,1e-8,1e-6],["10⁻¹⁷","10⁻¹⁴","10⁻¹¹","10⁻⁸","10⁻⁶"])
    b.set_ylim(3e-18,1.4e-6)
    b.plot([],[],"-o",color=BLUE,mfc="white",ms=4,label="Fixed normal (+)")
    b.plot([],[],"-o",color=GRAY,mfc="white",ms=4,label="Scalar (+)")
    b.plot([],[],"D",color=INK,ms=4,label="Single exception")
    b.legend(ncol=3,loc="upper center",bbox_to_anchor=(.58,1.13),
             frameon=False,borderaxespad=.12,handletextpad=.35,columnspacing=.75)
    batch.publish(f,"S33_pretension_cut_geometric_compatibility",2,rows,
                  dict(original_cut_and_rule_rows=1536,compatibility_table_cells=16,
                       absolute_centre_ranges=8,original_exception_separation_mm2=fixed[0]["strict_separation_mm2"]))

def render(batch):
    for draw in (draw_rotations,draw_first_installation,draw_q1,draw_chords):
        draw(batch)
