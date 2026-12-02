
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
STAGE = HERE.parents[1]
A = STAGE / "06_审查记录" / "abaqus"
F = HERE.parent
source_records = []


def load(base, relative, expected=None):
    path = base / relative
    if path.stat().st_size > 500_000 or path.suffix.lower() not in {".json", ".csv"}:
        raise ValueError(f"Unexpected input size or type: {path}")
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if expected is not None and expected != actual:
        raise ValueError(f"Declared hash differs: {path}")
    source_records.append({"path": path.as_posix(), "bytes": len(raw), "sha256": actual})
    if path.suffix.lower() == ".csv":
        return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    return json.loads(raw)


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ratio(x):
    return float(Fraction(x))


def floats(xs):
    return [ratio(x) for x in xs]


def emit(name, panels, exact, caption):
    target = HERE / name
    target.mkdir(exist_ok=True)
    write(target / "plot_data.json", panels)
    write(target / "source_evidence.json", {"sources": list(source_records), "exact_display_inputs": exact})
    (target / "caption_en.md").write_text(caption.strip() + "\n", encoding="utf-8")
    source_records.clear()


coupon = load(F, "C96连接器小试实测校准_20261113/C96ConnectorCoupon01_native_calibration.csv")
calibration = load(A, "continuation_20261113_233100_C96_independent_connector_coupon_cold/C96ConnectorCoupon01_own_actual_native_calibration_verified.json")
assert calibration["all_registered_observation_budget_checks_passed"]
assert calibration["evaluated_checks"] == 34
by_mark = {r["mark_id"]: r for r in coupon}
assert len(by_mark) == 14
for row in coupon:
    assert ratio(row["exact_value"]) == float(row["decimal_value"])

def mark(id):
    return float(by_mark[id]["decimal_value"])

moments = [[mark(f"moment-{case}-{axis}") for axis in range(3)]
           for case in ("uv_couple", "uv_plus_net", "parallel_holdout")]
emit("connector_coupon_calibration",
     {"moment": moments, "force": [mark(f"force-{i}") for i in "xyz"],
      "point": [mark(f"point-{i}") for i in ("coord", "cu")]}, coupon, """
**Independent connector coupon calibration.** (a) Support reaction moments obtained by transporting the original reactions with the saved nodal coordinates for three accepted loading states: an in-plane couple, the same couple superposed with a small net force, and a force-parallel couple holdout. (b) Measured net reaction force for the superposed-force state. (c) Signed deviations from the controlled 2 µm gap change read independently from the nodal coordinates and the connector relative displacement. All 34 previously specified observation checks are satisfied for this coupon. Its measurement budgets apply to these controlled numerical tests.
""")

intervals = load(F, "C96_工程4_11端矩残差_20261112/C96_engineering_4_11_same_point_moment_residual.csv")
_ = load(A, "continuation_20261112_C96_engineering_dual_postclose/C96_engineering_4_11_moment_interval_figure_source.json")
assert len(intervals) == 12 and sum(int(r["includes_zero"]) for r in intervals) == 4
for i,r in enumerate(intervals):
    assert [r["root"], r["global_component"]] == [str((81,83,99,101)[i//3]), "XYZ"[i % 3]]
    for k in ("point","lower","upper"):
        assert abs(float(r[k+"_N_mm"])-ratio(r[k+"_exact_rational"])) <= 1e-13
emit("flange_bolt_end_moment_residual",
     {"point":[float(r["point_N_mm"]) for r in intervals],
      "lo":[float(r["lower_N_mm"]) for r in intervals],
      "hi":[float(r["upper_N_mm"]) for r in intervals],
      "includes_zero":[int(r["includes_zero"]) for r in intervals]}, intervals, """
**Bolt end-moment balance using the shared mesh position.** The residual is M₁ + M₂ + [(X₂ − X₁) + (u₂ − u₁)] × F₂ about end 1 for four registered flange-bolt cuts at the accepted installation state (step 4, increment 11). Points are saved-word centers. Horizontal bars propagate the decimal section-output and binary displacement storage intervals while holding the mesh coordinates at their stored values. (a) The eight global components whose intervals exclude zero. (b) The four components whose intervals include zero, on an expanded scale. The result tests balance at the shared mesh position. The two physical side coordinates and any independent sectional couple remain unresolved.
""")

root = load(A, "continuation_20261112_C96_4_11_pretension_point_and_couple/C96_4_11_pretension_point_and_couple_verified.json")
u1 = load(A, "continuation_20261112_C96_own_4_11_root_U1/own_root_U1_exact_dual_balance.json",
          root["sources"]["own_U1_point_and_wrench"]["sha256"])
exact=[]
for k in ("81","83","99","101"):
    a = root["rows"][k]
    b = u1["results"][k]
    assert a["minus_n_dot_F2_strictly_inside_RF1_rounding_cell"]
    assert b["joint_saved_channels_at_exact_U1"]["joint_feasible_witness"]
    assert all(b["contrasts"].values())
    exact.append({"rf":a["own_RF1_saved_value"],"rf_word":a["own_RF1_saved_word"],
                  "rf_cell":a["RF1_cell"],"rf_difference":a["RF1_minus_signed_axial_force_exact_cell"],
                  "u1":b["U1_exact"],"u1_word":b["U1_word_BE"],
                  "alpha":b["conditional_necessary_alpha"],"u1_cell":b["U1_cell"]})
emit("pretension_projection_and_normal_offset",
     {"rf":[ratio(r["rf"]) for r in exact],
      "diff":[-1000*mean(floats(r["rf_difference"])) for r in exact],
      "diff_lo":[-1000*ratio(r["rf_difference"][1]) for r in exact],
      "diff_hi":[-1000*ratio(r["rf_difference"][0]) for r in exact],
      "cell_half":[500*(ratio(r["rf_cell"][1])-ratio(r["rf_cell"][0])) for r in exact],
      "u":[ratio(r["u1"]) for r in exact],
      "alo":[ratio(r["alpha"][0]) for r in exact],
      "ahi":[ratio(r["alpha"][1]) for r in exact]}, exact, """
**Consistency of bolt-end force and pretension-control output.** At the accepted installation state (step 4, increment 11), (a) shows the saved axial control reactions at the four registered cuts. (b) gives the difference between the projected section end force −n·F₂ and the axial reaction. The band is the reaction storage interval relative to its center. (c) compares the original positive relative control displacement U1 with the conditional normal-offset interval required by the zero-additional-couple hypothesis. A joint saved-value balance is feasible at the positive U1 center at each cut. Zero displacement and the opposite sign are excluded within this hypothesis. The equivalent offset depends on the imposed direction and couple assumption, so the actual side-resolved application point remains unresolved.
""")

origin = load(A, "continuation_20261115_104600_Fine01_live_and_C96_native_moment_independent/C96_contact_moment_origin_translation_SVG_verified.json")
absolute = load(A, "continuation_20261115_104600_Fine01_live_and_C96_native_moment_independent/C96_original_wrench_origin_shift_necessary_conditions_verified.json", origin["scope_SHA"])
assert origin["zero_excluded_all_three"]
assert all(x["necessary_condition_rejects_origin_translation"] for x in absolute["comparisons"].values())
bounds = [origin["intervals_parallel_moment_Nmm"][k] for k in ("N","T","S")]
emit("contact_moment_origin_invariance", {"bounds":[x["approximate"] for x in bounds]}, bounds, """
**Test of an origin-shift explanation for flange contact moments.** The moment difference is the saved whole-surface history moment minus the nodal-force moment reconstructed about the common origin at the accepted installation state (step 4, increment 11). (a) Force-parallel projection intervals for pressure and total contact. (b) The friction contribution on its own scale. The interval bars enclose the admissible projections under the archived force, position and moment storage intervals. An origin shift changes only the force-perpendicular part of a moment. Each of the three intervals excludes zero, ruling out translation of the origin as the sole reconciliation for these saved quantities under the stated enclosures.
""")

pure = load(A, "continuation_20261112_010100_b31_pure_axial_actual_readout/B31_actual_strain_area_figure_and_source_checks.json")
rows=pure["endpoint_figure_data"]
assert len(rows)==12
pure_panels=[]
for branch in ("NO","ON"):
    for owner in ("B31_MAIN","B31_SIDE"):
        subset=sorted((r for r in rows if r["branch"]==branch and r["owner"]==owner),key=lambda r:Fraction(r["U_mm"]))
        assert len(subset)==3
        pure_panels.append({"x":[ratio(r["U_mm"]) for r in subset],
                            "strain":[ratio(r["SE1_minus_prescribed_engineering_microstrain"]) for r in subset],
                            "alo":[ratio(r["A_ratio_delta_percent_interval"][0]) for r in subset],
                            "ahi":[ratio(r["A_ratio_delta_percent_interval"][1]) for r in subset]})
emit("beam_pure_axial_strain_and_area", {"branches": pure_panels}, rows, """
**Pure axial beam extension with and without geometric nonlinearity.** Two circular beam sections with radii 21.653 and 12.095 mm are loaded to three prescribed end displacements from an initial length of 256 mm. (a) Saved axial section strain minus prescribed engineering strain u/L₀. (b) Conditional section-area change inferred from the native section force divided by the native axial stress, relative to the nominal card area. The intervals propagate saved-value rounding. Line type distinguishes the geometric setting and marker fill distinguishes the radii. Overlapping results for the two radii are retained at their original coordinates.
""")

bending = load(A, "continuation_20261115_043400_B31_section_point_actual/B31SectionPointObs01_own_FIL_IVOL_integrated_resultants_verified.json")
rows=[r for r in bending["rows"] if r["key"][0]==2]
assert len(rows)==8 and len({(r["element"], tuple(r["key"])) for r in rows})==8
x = sorted(rows,key=lambda r:(r["element"],r["key"][1]))
bends=[]
for L in ("deformed_chord_256_25_mm","original_chord_256_mm"):
    z=[]
    for field in ("SF1_N","SM1_Nmm","SM2_Nmm"):
        c=[r["resultant_saved_minus_candidate"][L][field] for r in x]
        z.append([max(abs(o) for o in r["decimal"]) for r in c])
    bends.append(z)
emit("biaxial_beam_section_integration", {"bounds":bends}, rows, """
**Section resultant recovery from native beam stresses and integration volumes.** Four accepted biaxial increments are shown for circular sections of radii 12.095 mm (a–c) and 21.653 mm (d–f). The 17 native stress points are weighted by their saved integration volumes divided by the candidate length. The moments additionally use the nominal polar lever arms. Points show the upper absolute residual bound between each recovered component and its same-address saved resultant. The two candidates use the 256.25 mm deformed chord or the 256 mm initial chord. Strict storage-cell overlap is assessed separately from the size of the residual. A small bound does not necessarily imply exact stored-cell agreement.
""")

fil = load(F, "SingleS_own_FIL101_material_layout_final_20261103/plot_complete.json")
materials = load(A, "SingleS_own_FIL101_material_display_actual_20261103/plot101_native_FIL.csv", fil["plot_data"]["sha256"])
assert [int(r["increment"]) for r in materials]==list(range(101))
series={k:[float(r[k]) for r in materials] for k in materials[0] if k!="increment"}
emit("finite_rotation_beam_material_directions", series, [], """
**Saved section directions and axial stress diagnostics along a finite proportional-loading branch.** The horizontal coordinate is the native load proportionality factor from one accepted initial state and 100 increments of a geometric-nonlinear arc-length path. Each of 96 bolts supplies 10 beam members. (a) Maximum unsigned angle from each member's initial saved section axes and their cross product, evaluated over all 960 members at each state. (b) Maximum absolute contrast between the mean of four registered section stresses and the axial resultant divided by the declared fixed reference area, grouped by bolt role. (c) The lowest and highest axial section force over the 960 members. The curves describe one numerical path.
""")

solid = load(A, "continuation_20261120_222500_R07_closed_solid_delta_and_FineRef_dispatch_preparation/R07_two_frame_solid_saved_delta_SVG_vertex_model.json")
qa_descriptor=solid["sources"]["independent_data_QA"]
qa=load(Path(qa_descriptor["path"]).parent,Path(qa_descriptor["path"]).name,qa_descriptor["sha256"])
assert qa["actual_pairs"]==56082 and qa["all36_min_max_abs_and_complete_tie_addresses_match"]
extrema=[]
for panel in solid["panels"]:
    extrema.append([[ratio(p["minimum"]["exact_rational"]),ratio(p["maximum"]["exact_rational"])]
                    for p in panel["points"]])
assert len(extrema)==6 and all(len(panel)==6 for panel in extrema)
assert min(min(row[0] for row in panel) for panel in extrema)==-73/65536
emit("solid_stress_first_service_increment", {"extrema":extrema}, solid["panels"], """
**First-increment change of saved solid stresses under service loading.** Components in (a–f) are S11, S22, S33, S12, S13 and S23 in the fixed assembly-global basis. The endpoints of each vertical segment are the minimum and maximum signed differences over the registered integration-point addresses of one solid instance. The two saved states belong to step 5, at increment 0 and the first accepted increment, in the geometrically nonlinear flange model with the 68 × 2 sampling configuration. Across six instances and 9,347 addresses, 56,037 of the 56,082 saved component values change. Two S33 minima share the largest absolute change, 0.001114 MPa. The extrema may occur at different integration points. They describe the observed increment, without a stress-range interpretation over a full service cycle. The six labeled groups follow the registered instance order.
""")
print("Prepared eight scoped publication datasets.")

