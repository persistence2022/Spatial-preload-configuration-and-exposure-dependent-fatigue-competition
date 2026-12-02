
from collections import Counter
from fractions import Fraction
from itertools import groupby
import math
import struct

from figure_common import (BLUE, GRAY, GREEN, GRID, INK, LIGHT,
    axis, checked_line, clean_ticks, figure, fraction, panels2, same_numeric)

def read_capstone(report):
    answer=[]
    for row in (report["last_accepted"],*report["added_unaccepted"]):
        answer.append(dict(run="Lower cap",increment=row["key"][1],
                           attempt=row["attempt"],accepted=int(not row["attempt"].endswith("U")),
                           dt_word=row["printed_words"][-1],iterations=row["iteration_counts"][1]))
    assert len(answer)==3 and [d["increment"] for d in answer]==[101,102,102]
    return answer

def draw_cutbacks(batch):
    old=batch.csv("cutback_a")
    rows=[dict(run="Original cap",increment=int(r["increment"]),attempt=r["attempt"],
               accepted=int(r["accepted"]),dt_word=r["msg_increment_word"],iterations=int(r["equilibrium_iterations"])) for r in old]
    assert len(rows)==15 and sum(r["accepted"] for r in rows)==8
    lower=read_capstone(batch.json("cutback_b"))
    f,a,b=panels2(86)
    levels=[(a,rows,1e-5,GRAY),(b,rows[-3:]+lower,1e-6,BLUE)]
    for ax,observed,floor,color in levels:
        for (run,key),group in groupby(observed,key=lambda r:(r["run"],r["increment"])):
            points=list(group)
            x=[key+(-.12 if r["attempt"].startswith("1") else .12) for r in points]
            y=[float(r["dt_word"]) for r in points]
            clr=GRAY if run=="Original cap" else BLUE
            if len(points)==2:
                checked_line(ax,x,y,"-",color=LIGHT,lw=.7,zorder=2)
            for xx,yy,r in zip(x,y,points):
                checked_line(ax,[xx],[yy],"o",color=clr,mfc=clr if r["accepted"] else "white",
                             ms=4.3,mew=.88,zorder=3)
        ax.set_yscale("log")
        ax.set_yticks([1e-6,1e-5,1e-4],["10⁻⁶","10⁻⁵","10⁻⁴"])
        ax.set_ylim(7.3e-7,8e-4)
        ax.axhline(1e-5,color=GRAY,ls=":",lw=.8)
        if ax is b:
            ax.axhline(floor,color=color,ls=":",lw=.8)
        ax.set_xticks(range(91,100) if ax is a else [98,99,101,102])
        ax.set_xlabel("Increment in step 7")
        ax.set_ylabel("Printed trial increment")
    a.plot([],[],"o",mfc=GRAY,color=GRAY,ms=4,label="Accepted")
    a.plot([],[],"o",mfc="white",color=GRAY,ms=4,label="Rejected")
    a.legend(loc="upper right",frameon=False,handletextpad=.35,borderaxespad=.15)
    b.plot([],[],"-",color=GRAY,label="Original limit")
    b.plot([],[],"-",color=BLUE,label="Lower limit")
    b.legend(loc="upper right",frameon=False,borderaxespad=.15)
    batch.publish(f,"S26_step_increment_cutbacks",2,rows+lower,
                  dict(first_record_count=15,second_terminal_record_count=3,raw_printed_decimal_dt_retained=True))

def draw_clocks(batch):
    data=batch.json("clock")
    assert data["own_ODB_full_load_state_count"]==1220 and data["own_three_points_ODB_joint_load_response_words"]==234
    assert data["diagnostic_S11_S12_cell_counts"]=={"checked_at_equal_exact_step_time":30,"closed_saved_cell_intersections":30}
    f=figure(127)
    a=axis(f,[.33,.63,.64,.26],"a",None)
    b=axis(f,[.13,.13,.84,.34],"b")
    keys=["/".join(map(str,row["key"])) for row in data["rows"]]
    formatted=["Same-file load and stress","Exact step time","Exact total time","Load factor in ODB"]
    a.set_xlim(-.51,5.5);a.set_ylim(3.5,-.5)
    a.set_xticks(range(6),keys)
    a.set_yticks(range(4),formatted)
    a.tick_params(left=False,length=0)
    a.spines[["left","bottom"]].set_visible(False)
    a.set_xlabel("Saved step / increment")
    rows=[]
    colors=[BLUE,GREEN,GRAY]
    markers=["o","^","s"]
    for i,e in enumerate(data["rows"]):
        c=e["clocks"]
        for yy,val in enumerate((True,c["step_exact"],c["total_vs_exact_sum"],None)):
            marker="o" if val is True else "x" if val is False else "_"
            col=GREEN if val is True else GRAY
            checked_line(a,[i],[yy],marker,mfc=col,mec=col,ms=4.8,ls="none")
            rows.append(dict(key=keys[i],panel="clock",quantity=formatted[yy],point="",component="",
                 display="available" if val is True else "unequal" if val is False else "not saved",exact=""))
        if c["step_exact"]:
            for j,v in enumerate(e["addresses"]):
                for ii,key in enumerate(("S11","S12")):
                    z=v["same_saved_step_time_diagnostics"][key];assert z["conditionally_intersect"]
                    h=z["difference_normalized_by_relevant_ODB_half_cell"]
                    yy=fraction(h)
                    checked_line(b,[i+(j-1)*.16+(ii-.5)*.065],[yy],markers[j],color=colors[j],
                                 mfc=colors[j] if ii==0 else "white",ms=4,mew=.7)
                    rows.append(dict(key=keys[i],panel="precision",quantity="centre difference / half cell",
                                       point=str(j+1),component=key,display=repr(yy),exact=h))
    for y in (-1,0,1):b.axhline(y,ls=":" if y else "-",lw=.57,color=GRAY,zorder=1)
    b.set_xlim(-.5,5.5);b.set_ylim(-1.17,1.17)
    b.set_xticks(range(6),keys)
    b.set_xlabel("Saved step / increment")
    b.set_ylabel("Centre difference / half cell")
    for nm,m in [("Available or equal","o"),("Unequal","x"),("Not saved","_")]:
        a.plot([],[],m,color=GREEN if m=="o" else GRAY,ms=4.8,label=nm)
    a.legend(frameon=False,ncol=3,loc="upper center",bbox_to_anchor=(.51,1.28),
            columnspacing=.9,handletextpad=.3,borderaxespad=0)
    b.plot([],[],"o",color=GRAY,mfc=GRAY,label="S11")
    b.plot([],[],"o",color=GRAY,mfc="white",label="S12")
    b.legend(frameon=False,ncol=2,loc="upper right",bbox_to_anchor=(1,1.14),borderaxespad=.15,handletextpad=.3)
    assert len(rows)==54
    batch.publish(f,"S27_saved_observation_clock_compatibility",2,rows,
                  dict(exact_clock_indicators=24,signed_exact_saved_cell_differences=30))

def draw_arc(batch):
    main=batch.csv("riks_main")
    prefix=batch.json("riks_prefix")
    audit=batch.json("riks_history_review")
    assert len(main)==100 and len(prefix)==47 and audit["new_native_extra_scalars60"]==60
    assert not audit["full_clock_join_accepted"]
    age=[int(r["increment"]) for r in main]
    le=[float.fromhex(r["LPF_hex"]) for r in main]
    u=[float.fromhex(r["U1_hex"]) for r in main]
    assert age==list(range(1,101)) and all(x<y for x,y in zip(le,le[1:]))
    assert le[-1]==0.43078503012657166
    for i,r in enumerate(main):
        assert float(r["LPF_decimal17"])==le[i] and float(r["U1_decimal17"])==u[i]
    pref=[r["increment"] for r in prefix]
    mu=[float.fromhex(r["mu_hex"]) for r in prefix]
    assert pref==list(range(47)) and mu[-1]==float(audit["last_unique_prefix_mu_decimal17"])
    f=figure(122)
    a=axis(f,[.12,.62,.845,.255],"a")
    b=axis(f,[.12,.14,.352,.31],"b")
    c=axis(f,[.62,.14,.345,.31],"c")
    checked_line(a,age,le,color=BLUE,label="Accepted states")
    a.axhline(.55,color=GRAY,ls=":",label="Requested load factor")
    a.set_ylim(-.03,.60);a.set_xlim(0,102);a.set_xticks([0,25,50,75,100])
    a.legend(loc="lower right",borderaxespad=.3,ncol=2,frameon=False)
    a.set_xlabel("Accepted increment");a.set_ylabel("Load factor")
    checked_line(b,u,le,color=BLUE)
    b.set_xlabel("Reference-point U1 (mm)");b.set_ylabel("Load factor")
    clean_ticks(b)
    checked_line(c,pref,mu,color=GREEN)
    c.axvline(46,color=GRAY,ls=":",lw=.68)
    c.scatter([46],[mu[-1]],facecolors="white",edgecolors=GREEN,s=14)
    c.set_xlim(-1,48);c.set_xticks([0,10,20,30,40,46])
    c.set_xlabel("Continuation increment");c.set_ylabel("Continuation load factor")
    rows=[dict(segment="First finite branch",increment=k,load_factor_word=r["LPF_hex"],
               displacement_U1_word=r["U1_hex"],native_abscissa_word=r["native_abscissa_hex"])
          for k,r in zip(age,main)]
    rows.extend(dict(segment="Unique continuation prefix",increment=r["increment"],load_factor_word=r["mu_hex"],
                  displacement_U1_word=r["node5_vectors"]["U1"],native_abscissa_word=r["abscissa_hex"]) for r in prefix)
    batch.publish(f,"S28_finite_arc_length_and_unique_prefix",3,rows,
                  dict(original_branch_LPF_and_displacement_exact=100,continued_unique_clock_words=47,
                       distinct_repeated_history_rows_preserved_in_source=True))

def draw_springs(batch):
    data=batch.json("spring_joint")
    keys=["GROUND_A","GROUND_B","CROSS_AB"]
    names=["Ground A","Ground B","Cross spring"]
    nominal=[Fraction(2),Fraction(5),Fraction(3)]
    decoy=list(map(Fraction,data["previous_global_only_ambiguity"]["coefficients_N_per_mm"]))
    assert data["previous_global_only_ambiguity"]["feasible_without_any_signed_spring_force_rows"]
    assert len(data["previous_global_only_ambiguity"]["refused_by_own_actual_print_cells"])==3
    f,a,b=panels2(89)
    rows=[]
    for i,(key,kg,label,alt) in enumerate(zip(keys,nominal,names,decoy)):
        lo,hi=[Fraction(q["exact"]) for q in data["both"]["conditional_tight_coefficient_intervals"][key]]
        for version in ("direct","proxy"):
            assert [Fraction(q["exact"]) for q in data[version]["conditional_tight_coefficient_intervals"][key]]==[lo,hi]
        y=[float(100*(v/kg-1)) for v in (lo,hi)]
        checked_line(a,y,[i-.12,i-.12],"-o",color=BLUE,mfc="white",ms=4,lw=1)
        checked_line(a,y,[i+.12,i+.12],"--s",color=GRAY,mfc="white",ms=4,lw=.82)
        d=float(100*(alt/kg-1))
        checked_line(b,[0,d],[i,i],"-",color=LIGHT,lw=.8)
        checked_line(b,[d],[i],"x",color=GRAY,ms=6)
        rows.append(dict(spring=label,nominal_N_per_mm=str(kg),direct_min_exact=str(lo),direct_max_exact=str(hi),
                         proxy_min_exact=str(lo),proxy_max_exact=str(hi),global_only_alternative_exact=str(alt)))
    for ax in (a,b):
        ax.set_ylim(2.75,-.75)
        ax.set_yticks(range(3),names)
        ax.axvline(0,color=INK,linestyle=":",lw=.7)
        ax.set_xlabel("Deviation from nominal stiffness (%)")
    a.set_xlim(-.043,.031);a.set_xticks([-.04,-.03,-.02,-.01,0,.01,.02,.03])
    b.set_xlim(-24,39);b.set_xticks([-20,-10,0,10,20,30])
    a.plot([],[],"-o",color=BLUE,mfc="white",ms=4,label="Direct")
    a.plot([],[],"--s",color=GRAY,mfc="white",ms=4,label="Proxy")
    a.legend(frameon=False,ncol=2,loc="upper center",bbox_to_anchor=(.53,1.17),
            columnspacing=1,handletextpad=.30)
    b.plot([],[],"x",color=GRAY,ms=5,label="Excluded by local forces")
    b.legend(frameon=False,loc="upper center",bbox_to_anchor=(.54,1.17),handletextpad=.25)
    batch.publish(f,"S29_local_spring_identification",2,rows,
                  dict(common_exact_endpoints=6,independently_admitted_global_only_decoys_rejected=3))

def render(batch):
    for draw in (draw_cutbacks,draw_clocks,draw_arc,draw_springs):
        draw(batch)
