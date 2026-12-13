from pathlib import Path
from decimal import Decimal, localcontext
from itertools import product
from fractions import Fraction
import argparse
import csv


HERE = Path(__file__).resolve().parent
TABLE = "Research_Assets/02_分析代码与数据/data/spatial_resistance_competition_36.csv"
REFERENCE = "Baseline_Data/Data019/spatial_pairs.csv"
SCENARIOS = ("EC3", "F1", "W3")
WELDS = ("weld_DNV_sector", "weld_DNV_normal", "weld_IIW_sector", "weld_IIW_normal")
LAYOUTS = ("uniform", "weak_45_deg", "weak_225_deg")
RADII = tuple(map(Fraction, ("0.01", "0.025", "0.05", "0.1", "0.2")))


def decimal(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def read_index(path, fields, expected):
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[name] for name in fields)
            if key in result:
                raise ValueError(f"Duplicate key {key}")
            result[key] = row
    if set(result) != set(expected):
        raise ValueError(f"Unexpected coverage in {path.name}")
    return result


def populations(row):
    x = tuple(Fraction(row[name]) for name in ("main_D", "side_D", "weld_D"))
    if min(x) <= 0 or max(x[:2]) != Fraction(row["all_bolt_D"]):
        raise ValueError("Invalid population damage")
    return x


def linked_extrema(x, y, e):
    def peak(a, b):
        return max((1 + e) * bi / max((1 + e) * ai, (1 - e) * max(a)) for ai, bi in zip(a, b))
    return 1 / peak(y, x), peak(x, y)


def linked_tie(x, y):
    if max(x) == max(y):
        return Fraction(0)
    if max(x) > max(y):
        x, y = y, x
    eligible = [a for a, b in zip(x, y) if b <= a]
    if not eligible:
        return None
    return (max(y) - max(eligible)) / (max(y) + max(eligible))


def independent_tie(a, b):
    return abs(a - b) / (a + b)


def preserves(low, high, nominal):
    return (low > 1 and nominal > 1) or (high < 1 and nominal < 1)


def write(path, rows):
    with path.open("x", newline="", encoding="utf-8") as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        for row in rows:
            out.writerow({k: format(decimal(v) if isinstance(v, Fraction) else v, ".17g")
                          if isinstance(v, (Fraction, Decimal)) else v for k, v in row.items()})


def compare(root, destination):
    index = read_index(root / TABLE, ["resistance", "weld_definition", "layout"],
                       product(SCENARIOS, WELDS, LAYOUTS))
    ref = read_index(root / REFERENCE, ["resistance", "weld_definition"], product(SCENARIOS, WELDS))
    thresholds, intervals, counts, grouped = [], [], [], []
    margins = []
    for r, w in product(SCENARIOS, WELDS):
        x, y = (populations(index[r, w, name]) for name in LAYOUTS[1:])
        key = dict(resistance=r, weld_definition=w)
        gm, gs, gw = (b / a for a, b in zip(x, y))
        gb, gn = max(y[:2]) / max(x[:2]), max(y) / max(x)
        ratio = gb / gw
        delta = decimal(ratio).ln()
        check = dict(delta_C=delta, Gmain=decimal(gm), Gside=decimal(gs), Gweld=decimal(gw), Gnode=decimal(gn))
        if any(abs(v - Decimal(ref[r, w][k])) > Decimal("1e-13") for k, v in check.items()):
            raise ValueError(f"Inconsistent pair {key}")
        linked_min, linked_max = min(gm, gs) / gw, max(gm, gs) / gw
        worst = ratio * Fraction(9, 11)**2
        margins.append(dict(**key, nominal_ratio_gain=ratio,
                            arbitrary_positive_shared_minimum_percent=100*(linked_min-1),
                            independent_ten_percent_minimum_percent=100*(worst-1)))
        c0, c1 = (max(z[:2]) / z[2] for z in (x, y))
        first = min(independent_tie(c0, 1), independent_tie(c1, 1))
        d = decimal(ratio).sqrt()
        root_tie = independent_tie(d, Decimal(1))
        joint_tie = independent_tie(gn, 1)
        linked_joint = linked_tie(x, y)
        linked_comp = linked_tie(x[:2], tuple(z / gw for z in y[:2]))
        thresholds.append(dict(**key, **check, Gbolt=gb, independent_delta_C_tie=root_tie,
                               independent_Gnode_tie=joint_tie,
                               independent_both_signs_tie=min(root_tie, decimal(joint_tie)),
                               linked_delta_C_infimum=decimal(linked_min).ln(),
                               linked_delta_C_supremum=decimal(linked_max).ln(),
                               linked_delta_C_tie=linked_comp if linked_comp is not None else "none",
                               linked_Gnode_tie=linked_joint if linked_joint is not None else "none",
                               endpoint_bolt_weld_tie=first))
        for e in RADII:
            scale = (1 + e) / (1 - e)
            for mode in ("independent", "linked"):
                if mode == "independent":
                    lower, upper = ratio / scale**2, ratio * scale**2
                    node_low, node_high = gn / scale, gn * scale
                else:
                    a, b = linked_extrema(x[:2], y[:2], e)
                    lower, upper = a / gw, b / gw
                    node_low, node_high = linked_extrema(x, y, e)
                cs = preserves(lower, upper, ratio)
                ns = preserves(node_low, node_high, gn)
                keep = first > e
                intervals.append(dict(**key, mode=mode, epsilon=e,
                                      delta_C_min=decimal(lower).ln(), delta_C_max=decimal(upper).ln(),
                                      Gnode_min=node_low, Gnode_max=node_high,
                                      delta_C_sign=int(cs), Gnode_sign=int(ns),
                                      both_signs=int(cs and ns), both_bolt_weld_labels=int(keep),
                                      weld_to_bolt_switch=int(keep and c0 < 1 < c1),
                                      all_signs_and_labels=int(cs and ns and keep)))
    for mode, e in product(("independent", "linked"), RADII):
        for name in ("all",) + SCENARIOS:
            pool = [z for z in intervals if z["mode"] == mode and z["epsilon"] == e
                    and (name == "all" or name == z["resistance"])]
            values = {col: sum(z[col] for z in pool) for col in ("delta_C_sign", "Gnode_sign", "both_signs",
                      "both_bolt_weld_labels", "weld_to_bolt_switch", "all_signs_and_labels")}
            counts.append(dict(mode=mode, epsilon=e, resistance=name, comparisons=len(pool), **values))
    for r in ("all",) + SCENARIOS:
        rows = [t for t in thresholds if r == "all" or t["resistance"] == r]
        row = dict(resistance=r, comparisons=len(rows))
        for field in ("independent_delta_C_tie", "independent_Gnode_tie", "independent_both_signs_tie",
                      "linked_Gnode_tie", "endpoint_bolt_weld_tie", "linked_delta_C_infimum"):
            vals = [t[field] for t in rows if t[field] != "none"]
            row[field + "_min"] = min(vals) if vals else "none"
            row[field + "_max"] = max(vals) if vals else "none"
        grouped.append(row)
    destination.mkdir(parents=True, exist_ok=False)
    write(destination / "layout_gain_bounds.csv", margins)
    for name, rows in (("layout_thresholds", thresholds), ("layout_intervals", intervals),
                       ("layout_counts", counts), ("layout_threshold_ranges", grouped)):
        write(destination / (name + ".csv"), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=HERE.parent)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with localcontext() as precision:
        precision.prec = 54
        compare(args.data_root, args.output)
