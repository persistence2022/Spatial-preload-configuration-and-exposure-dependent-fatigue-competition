"""Read the spectrum and recover signed stress histories at fixed material points."""
import csv
import gzip
import json
from fractions import Fraction

import numpy as np


LAYOUTS = (45, 225)
BOLT_CURVES = ("W3", "F1", "EC3")
WELDS = ("DNV_sector", "DNV_normal", "IIW_sector", "IIW_normal")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def spectrum(root):
    cells = list(rows(root / "Baseline_Data/Data008/verified_dimensionless_bin_axes.csv"))
    keys = [(int(r["source_row"]), int(r["source_column"])) for r in cells]
    check(len(cells) == len(set(keys)) == 1516, "Invalid spectrum keys")
    count = [Fraction(r["source_count_word"]) for r in cells]
    check(min(count) > 0 and sum(count) == Fraction("748835686.076833"), "Source counts")
    lo, hi = [], []
    for r in cells:
        m, d = Fraction(r["mean_q_exact"]), Fraction(r["range_q_exact"])
        a, b = Fraction(r["q_min_exact"]), Fraction(r["q_max_exact"])
        check(a == m - d/2 and b == m + d/2 and a < b, "Spectrum endpoints")
        check(abs(float(m) - float(r["mean_q"])) < 1e-13 and
              abs(float(d) - float(r["range_q"])) < 1e-13, "Dimensionless coordinates")
        lo.append(float(a))
        hi.append(float(b))
    lo, hi = np.array(lo), np.array(hi)
    j = keys.index((63, 118))
    check(-5 < lo[j] == lo.min() and hi[j] == hi.max() < 5, "DN63 support")
    check(np.count_nonzero((lo < 0) & (hi > 0)) == 178, "Zero crossings")
    return keys, lo, hi, np.array(count, dtype=float)


def load_axes(root):
    """Use state identity and the step/frame pair to align bolts with welds."""
    bolts = list(rows(root / "Bolt_Response/Inputs/States.csv.gz"))
    welds = list(rows(root / "Weld_Response/Data/States.csv"))
    ix = {(int(r["layout_deg"]), int(r["state"])): r for r in bolts if int(r["state"])}
    iy = {(int(r["layout_deg"]), int(r["sequence"])): r for r in welds}
    check(len(ix) == len(bolts)-2 == len(iy) == len(welds) == 346, "Load records")
    check(ix.keys() == iy.keys(), "Mismatched states")
    for key, x in ix.items():
        y = iy[key]
        check((x["step"], x["frame"]) == (y["step"], y["frame"]) and
              abs(float(x["step_time"]) - float(y["step_time"])) < 1e-12 and
              abs(float(x["q"]) - float(y["q"])) < 1e-12, "State identity")
    axes = {}
    for layout in LAYOUTS:
        q = np.array([float(iy[layout, i]["q"]) for i in range(46, 219)])
        check(np.array_equal(q[[0, 86, 172]], [5, -5, 5]), "Block limits")
        check((np.diff(q[:87]) < 0).all() and (np.diff(q[86:]) > 0).all(), "Branch order")
        axes[layout] = q
    return axes


def parameters(root):
    source = root / "Numerical_Tables/Fatigue_parameters.json"
    data = json.loads(source.read_text(encoding="utf-8-sig"))["definitions"]
    curves = {(r["population"], r["curve"]): r for r in data}
    for group in ("main", "side"):
        for curve in BOLT_CURVES:
            p = curves[group, curve]
            check(p["effective_section"] == curves[group, "W3"]["effective_section"],
                  "Inconsistent stress recovery")
            check((p["slope_above_knee"], p["slope_below_knee"]) == (3, 5), "Bolt slopes")
            check((p["cutoff_MPa"] is not None) == (curve == "EC3"), "Cutoff convention")
    p = curves["weld", "D"]
    check(p["slopes"] == [3, 5] and not p["finite_positive_range_cutoff"], "Weld law")
    return curves


def bolt_sections(root):
    """Store each section once at every saved state. Reject duplicate keys and gaps."""
    groups = {"main": 240, "side": 720}
    blocks, labels = {}, {}
    for layout in LAYOUTS:
        for group, size in groups.items():
            blocks[layout, group] = np.full((size, 174, 3), np.nan)
            labels[layout, group] = {}
    for r in rows(root / "Bolt_Response/Inputs/Sections.csv.gz"):
        layout, state, element = map(int, (r["layout_deg"], r["state"], r["element"]))
        bolt, inst = r["bolt"], r["instance"]
        group = bolt.split("_")[0]
        check(1 <= element <= groups[group] and r["ip"] == "1", "Section identifiers")
        check(state == 0 or 46 <= state <= 218, "Section state")
        name = f"{bolt} element {element}"
        ident = (name, inst, element, 1, "")
        check(labels[layout, group].setdefault(element, ident) == ident, "Section identity")
        slot = blocks[layout, group][element-1, state-45 if state else 0]
        check(np.isnan(slot[0]), "Duplicate section")
        slot[:] = r["SF1_N"], r["SM1_Nmm"], r["SM2_Nmm"]
    for group in groups:
        check(labels[45, group] == labels[225, group], "Layout section keys")
    for key, hist in blocks.items():
        check(np.isfinite(hist).all(), "Incomplete section histories")
        labels[key] = [labels[key][i+1] for i in range(len(hist))]
    return blocks, labels


def bolt_series(sections, curves, layout, group):
    blocks, labels = sections
    p = curves[group, "W3"]["effective_section"]
    area, z = p["fatigue_As_mm2"], p["fatigue_Zs_mm3"]
    angles = np.arange(-180., 180., 2.5)
    t = np.deg2rad(angles)
    proj = np.array([np.full_like(t, 1/area), np.sin(t)/z, -np.cos(t)/z])
    hist = blocks[layout, group][:, 1:]
    sig = np.einsum("ijk,kl->ilj", hist, proj, order="C").reshape(-1, 173)
    return labels[layout, group], angles, sig, {group: np.arange(len(sig))}


def weld_tensors(root, layout):
    stations = list(rows(root / "Weld_Response/Data/Stations.csv"))
    check([int(r["site_id"]) for r in stations] == list(range(1, 2809)), "Station order")
    x = np.full((len(stations), 173, 3), np.nan)
    for r in rows(root / f"Weld_Response/Data/Weld_tensors_{layout}.csv.gz"):
        site, seq = int(r["site_id"]), int(r["sequence"])
        check(1 <= site <= len(stations) and 46 <= seq <= 218, "Tensor key")
        slot = x[site-1, seq-46]
        check(np.isnan(slot[0]), "Duplicate tensor")
        slot[:] = r["sigma_nn_MPa"], r["sigma_tt_MPa"], r["tau_nt_MPa"]
    check(np.isfinite(x).all(), "Incomplete station histories")
    return stations, x


def weld_series(tensors, curves, method):
    stations, x = tensors
    ids = [i for i, r in enumerate(stations) if r["method"] == method]
    check(len(ids) == {"DNV": 1396, "IIW": 1412}[method], "Station count")
    selected = [stations[i] for i in ids]
    labels = [(r["hotspot"] + " station " + r["station"], r["instance"], "", "",
               int(r["site_id"])) for r in selected]
    p = curves["weld", "D"]
    t = np.array([float(r["thickness_mm"]) for r in selected])
    factor = np.maximum(1., t/p["reference_thickness_mm"])**p["thickness_exponent"]
    hist = x[ids] * factor[:, None, None]
    angles = np.arange(-60., 60.1, 2.5)
    rad = np.deg2rad(angles)
    proj = np.array([np.cos(rad)**2, np.sin(rad)**2, 2*np.cos(rad)*np.sin(rad)])
    sig = np.einsum("ijk,kl->ilj", hist, proj, order="C").reshape(-1, 173)
    pts = np.arange(len(sig))
    subsets = {method + "_sector": pts, method + "_normal": pts[len(rad)//2::len(rad)]}
    return labels, angles, sig, subsets
