"""Tabulate paired assessments and resolve contributions at the governing points."""
import csv
import math
from collections import defaultdict

import numpy as np

from histories import BOLT_CURVES, LAYOUTS, WELDS, check, rows


def save(out, name, records):
    it = iter(records)
    first = next(it)
    with (out / name).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(first))
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(it)


def paired(peaks):
    data = defaultdict(dict)
    for p in peaks:
        key = (p["branch"], p["route"], p["q_min"], p["q_max"])
        label = (p["layout_deg"], p["population"], p["curve"])
        check(label not in data[key], "Repeated population")
        data[key][label] = p["peak_damage"]
    check(len(data) == 273, "Path count")
    result, scans = [], defaultdict(list)
    for (mode, route, low, high), maxima in data.items():
        check(len(maxima) == 20, "Missing population")
        for curve in BOLT_CURVES:
            for weld in WELDS:
                row = dict(resistance=curve, branch=mode, route=route, q_min=low, q_max=high, weld=weld)
                for layout in LAYOUTS:
                    d = dict(main=maxima[layout, "main", curve], side=maxima[layout, "side", curve],
                             weld=maxima[layout, weld, "D"])
                    check(len(set(d.values())) == 3 and min(d.values()) > 0, "Tied or missing group")
                    row.update({f"{k}_{layout}": v for k, v in d.items()})
                    bolt = max(d["main"], d["side"])
                    first, second, _ = sorted(d.values(), reverse=True)
                    row[f"control_{layout}"] = max(d, key=d.get)
                    row[f"C_{layout}"] = math.log(bolt/d["weld"])
                    row[f"bolt_{layout}"] = bolt
                    row[f"joint_{layout}"] = first
                    row[f"group_tie_{layout}"] = (first-second)/(first+second)
                    row[f"bolt_weld_tie_{layout}"] = abs(bolt-d["weld"])/(bolt+d["weld"])
                    if route in ("support", "upper_scan"):
                        prefix = layout, curve, mode, low
                        if weld == WELDS[0]:
                            scans[prefix + ("main", "side")].append((high, d["main"]/d["side"]))
                        for group in ("main", "side"):
                            scans[prefix + (group, weld)].append((high, d[group]/d["weld"]))
                for item in ("main", "side", "weld", "bolt", "joint"):
                    row[item+"_gain"] = row[item+"_225"]/row[item+"_45"]
                row["delta_C"] = row["C_225"] - row["C_45"]
                row["controller_change"] = row["control_225"] != row["control_45"]
                result.append(row)
    brackets = []
    for (layout, curve, mode, low, first, second), path in scans.items():
        check(len(path) == 132, "Incomplete upper-limit scan")
        path.sort()
        for (a, u), (b, v) in zip(path, path[1:]):
            if (u-1)*(v-1) < 0:
                brackets.append(dict(layout_deg=layout, resistance=curve, branch=mode,
                                     q_min=low, numerator=first, denominator=second,
                                     q_left=a, q_right=b, ratio_left=u, ratio_right=v))
    return result, brackets


def block_checks(root, peaks, pairs):

    refs = {}
    for r in rows(root / "Bolt_Response/Results/Group_maxima.csv"):
        if r["setting"] == "full":
            key = (int(r["layout_deg"]), r["group"], r["curve"])
            refs[key] = (float(r["damage"]), float(r["angle_deg"]),
                         r["bolt"]+" element "+r["element"], r["instance"], int(r["ip"]))
    for r in rows(root / "Weld_Response/Results/Weld_control_and_sampling.csv"):
        if int(r["saved_states"]) == 173 and float(r["spacing_deg"]) == (
                0. if r["direction"] == "normal" else 2.5):
            key = (int(r["layout_deg"]), r["method"]+"_"+r["direction"], "D")
            refs[key] = (float(r["weld_damage"]), float(r["angle_deg"]),
                         r["hotspot"]+" station "+r["station"], int(r["site_id"]), "")
    check(len(refs) == 20, "Original peak count")
    for p in peaks:
        if p["route"] == "original_block":
            ref, angle, loc, area, ip = refs.pop((p["layout_deg"], p["population"], p["curve"]))
            check(abs(p["peak_damage"]/ref-1) < 1e-10, "Original peak magnitude")
            check((angle, loc, area, ip) == (p["angle_deg"], p["location"],
                  p["site_id"] or p["instance"], p["ip"]), "Original peak identity")
    check(not refs, "Missing original peaks")
    source = root / "Baseline_Data/Data019/spatial_pairs.csv"
    targets = {(r["resistance"], r["weld_definition"]): r for r in rows(source)}
    check(len(targets) == 12, "Original pair count")
    for p in pairs:
        if p["route"] == "original_block":
            r = targets.pop((p["resistance"], "weld_"+p["weld"]))
            for a, b in (("C_45", "C45"), ("C_225", "C225"), ("delta_C", "delta_C"),
                         ("main_gain", "Gmain"), ("side_gain", "Gside"),
                         ("weld_gain", "Gweld"), ("joint_gain", "Gnode")):
                check(abs(p[a]-float(r[b])) < 1e-10, "Original layout contrast")
    check(not targets, "Missing original pairs")


def cell_table(spec, cells):
    keys, lo, hi, counts = spec
    for (layout, mode), columns in cells.items():
        check(len(columns) == 23, "Cell column count")
        for j, (row, col) in enumerate(keys):
            yield dict(layout_deg=layout, branch=mode, source_row=row, source_column=col,
                       q_min=lo[j], q_max=hi[j], source_count=counts[j],
                       **{k: y[j] for k, y in columns.items()})


def upper_cells(spec, cells, peaks):
    keys, lo, hi, counts = spec
    result = []
    for p in peaks:
        route = p["route"]
        if route not in ("equal_bins", "source_counts"):
            continue
        label = f"{p['population']}_{p['curve']}_{route}"
        weights = counts if route == "source_counts" else np.ones(len(counts))
        y = cells[p["layout_deg"], p["branch"]][label] * weights
        total = math.fsum(y)
        check(math.isclose(total, p["peak_damage"], rel_tol=1e-13), "Exposure reconstruction")
        for n in (1, 10, 25, 100):
            threshold = np.sort(hi)[-n]
            selected = hi >= threshold
            contribution = math.fsum(y[selected])
            result.append(dict(layout_deg=p["layout_deg"], branch=p["branch"], route=route,
                               population=p["population"], curve=p["curve"], location=p["location"],
                               angle_deg=p["angle_deg"], rank_limit=n, q_max_at_rank=threshold,
                               cells=int(selected.sum()), exposure_fraction=math.fsum(weights[selected])/p["exposure"],
                               damage=contribution, damage_fraction=contribution/total))
    return result


def fibre_shares(spec, cells, fibres):
    """Contributions of upper-endpoint subsets without moving the comparison fibres."""
    _, _, hi, counts = spec
    descending = np.sort(hi)[::-1]
    for point in fibres:
        row = dict(point)
        y = cells[point["layout_deg"], point["branch"]][point["cell_column"]]
        for n in (1, 10, 25, 100):
            selected = hi >= descending[n-1]
            row[f"equal_top_{n}_fraction"] = math.fsum(y[selected])/point["equal_bins"]
            row[f"source_top_{n}_fraction"] = math.fsum(y[selected]*counts[selected])/point["source_counts"]
        yield row


def export(root, out, spec, peaks, cells, fibres):
    pairs, brackets = paired(peaks)
    block_checks(root, peaks, pairs)
    tails = upper_cells(spec, cells, peaks)
    out.mkdir(parents=True, exist_ok=False)
    save(out, "population_peaks.csv", peaks)
    save(out, "paired_controllers.csv", pairs)
    save(out, "scan_brackets.csv", brackets)
    save(out, "main_fibres.csv", fibre_shares(spec, cells, fibres))
    save(out, "upper_cells.csv", tails)
    save(out, "cell_damage.csv", cell_table(spec, cells))
