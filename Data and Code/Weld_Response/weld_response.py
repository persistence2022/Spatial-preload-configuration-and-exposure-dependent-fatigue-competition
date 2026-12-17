from pathlib import Path
import argparse
import csv
import gzip
import math
from collections import defaultdict
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Data"
DIRECTIONS = np.arange(-96, 97) * 0.625
METHODS = ("DNV", "IIW")
SIDES = (45, 225)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, table):
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(table[0]))
        out.writeheader()
        out.writerows(table)


def stress_states(layout, stations):
    states = [r for r in rows(DATA / "States.csv") if int(r["layout_deg"]) == layout]
    assert [int(r["sequence"]) for r in states] == list(range(46, 219))
    assert [float(states[i]["q"]) for i in (0, 86, 172)] == [5, -5, 5]
    n = len(stations)
    with gzip.open(DATA / f"Weld_tensors_{layout}.csv.gz", "rt", encoding="ascii") as f:
        table = np.loadtxt(f, delimiter=",", skiprows=1)
    assert table.shape == (173 * n, 5) and np.isfinite(table).all()
    a = table.reshape(173, n, 5)
    assert (a[:, :, 0] == np.arange(46, 219)[:, None]).all()
    idx = a[:, :, 1].astype(int) - 1
    assert (np.sort(idx, axis=1) == np.arange(n)[None, :]).all()
    local = np.empty((n, 173, 3), dtype=float)
    local[idx, np.arange(173)[:, None], :] = a[:, :, 2:]
    return local, states


def damage_law(ds):
    return np.where(ds >= 52.63, ds**3 / (10**12.164), ds**5 / (10**15.606))


def rainflow(x):
    x = x[np.r_[True, np.diff(x) != 0]]
    if len(x) < 2:
        return []
    d = np.diff(x)
    t = x[np.r_[True, d[1:] * d[:-1] < 0, True]]
    stack, ranges = [], []
    for s in t:
        stack.append(s)
        while len(stack) >= 3:
            dist = abs(stack[-2] - stack[-3])
            if abs(stack[-1] - stack[-2]) < dist:
                break
            if len(stack) == 3:
                ranges.append((0.5, dist))
                stack.pop(0)
            else:
                ranges.append((1.0, dist))
                del stack[-3:-1]
    for a, b in zip(stack, stack[1:]):
        ranges.append((0.5, abs(a - b)))
    return [(w, v) for w, v in ranges if v > 0]


def scalar_damage(x, scale):
    return sum(w * ((r * scale) ** 3 / (10**12.164) if r * scale >= 52.63
                    else (r * scale) ** 5 / (10**15.606)) for w, r in rainflow(x))


def damages(x, scale):
    d = np.diff(x, axis=-1)
    up = np.max(d, axis=-1)
    down = np.min(d, axis=-1)
    straight = (up <= 0) | (down >= 0)
    rev = (d[..., 1:] * d[..., :-1] < 0)
    two = (rev.sum(axis=-1) == 1) & (np.min(np.abs(d), axis=-1) > 0)
    pivot_id = 1 + np.argmax(rev, axis=-1)
    pivot = np.take_along_axis(x, pivot_id[..., None], axis=-1)[..., 0]
    ref = np.where(straight, x[..., -1], pivot)
    y = 0.5 * (damage_law(np.abs(x[..., 0] - ref) * scale[:, None]) +
               damage_law(np.abs(x[..., -1] - ref) * scale[:, None]))
    for j, k in zip(*np.nonzero(~(straight | two))):
        y[j, k] = scalar_damage(x[j, k], scale[j])
    return y


def transform(ang):
    a = np.deg2rad(ang)
    return np.column_stack((np.cos(a)**2, np.sin(a)**2, 2*np.sin(a)*np.cos(a)))


def projection(local, ang):
    a, b, c = transform([ang])[0]
    return (a * local[..., 0] + b * local[..., 1]) + c * local[..., 2]


def evaluate(data, scale, angles, frames):
    A, B, C = transform(angles).T
    damage, ranges = [], []
    for start in range(0, len(data), 64):
        block = data[start:start+64][:, frames, :]
        s = scale[start:start+64]
        x = ((block[:, None, :, 0] * A[None, :, None] + block[:, None, :, 1] * B[None, :, None])
             + block[:, None, :, 2] * C[None, :, None])
        damage.append(damages(x, s))
        ranges.append(np.ptp(x, axis=-1))
    return np.concatenate(damage), np.concatenate(ranges)


def competition(layout, mode, method, weld, anchors):
    r = anchors[(layout, method, mode)]
    dm, ds = float(r["main_D"]), float(r["side_D"])
    db = max(dm, ds)
    return dict(main_damage=dm, side_damage=ds, C=math.log(db/weld),
                control="weld" if weld > db else ("main" if dm > ds else "side"),
                tie_radius=abs(db-weld)/(db+weld))



def contrasts(criteria, layout, method, mode, test, start_d, start_r, new_d, new_r=None):
    cap = np.max(start_d)
    sig = start_d >= 0.001 * cap
    err = np.abs(new_d-start_d)
    if new_r is None:
        count, worst = "", ""
    else:
        gap = np.abs(new_r-start_r)
        count = np.count_nonzero(gap > np.maximum(0.1, 0.01 * start_r))
        worst = np.max(gap)
    criteria.append(dict(layout_deg=layout, method=method, direction=mode, comparison=test,
                         matched_entries=start_d.size, significant_entries=np.count_nonzero(sig),
                         significant_over_five_percent=np.count_nonzero(err[sig] > 0.05*start_d[sig]),
                         subthreshold_over_one_per_mille_of_peak=np.count_nonzero(err[~sig] > 0.001*cap),
                         peak_change_percent=100*(np.max(new_d)/cap - 1),
                         maximum_absolute_change_over_peak=np.max(err)/cap,
                         range_exceedances=count, max_abs_range_difference_MPa=worst))


def run(root, out):
    anchors = {}
    for r in rows(root / "Research_Assets" / "02_分析代码与数据" / "data" / "spatial_resistance_competition_36.csv"):
        if r["resistance"] == "W3" and r["layout"].startswith("weak_"):
            layout = int(r["layout"].split("_")[1])
            _, method, mode = r["weld_definition"].split("_")
            anchors[layout, method, mode] = r
    assert len(anchors) == 8
    stations = rows(DATA / "Stations.csv")
    assert len(stations) == 2808
    assert [int(r["site_id"]) for r in stations] == list(range(1, 2809))
    scale = np.maximum(1, np.array([float(r["thickness_mm"]) for r in stations])/25)**0.2
    points, comparisons = [], []
    source = {}
    criteria = []
    selections = defaultdict(set)
    for layout in SIDES:
        local, states = stress_states(layout, stations)
        source[layout] = local, states
        for method in METHODS:
            sites = np.flatnonzero([r["method"] == method for r in stations])
            assert len(sites) == {"DNV":1396, "IIW":1412}[method]
            full = np.arange(173)
            D, R = evaluate(local[sites], scale[sites], DIRECTIONS, full)
            cases = [(full, D, R, DIRECTIONS)]
            for length in (21, 3):
                keep = np.rint(np.linspace(0, 172, length)).astype(int)
                angles = DIRECTIONS[::4]
                d, ranges = evaluate(local[sites], scale[sites], angles, keep)
                cases.append((keep, d, ranges, angles))
            for keep, d, ranges, angles in cases:
                steps = [2.5, 1.25, 0.625, 0.0] if len(keep) == 173 else [2.5, 0.0]
                for step in steps:
                    mode = "normal" if step == 0 else "sector"
                    cols = np.flatnonzero(angles == 0) if step == 0 else np.flatnonzero(angles % step == 0)
                    sub = d[:, cols]
                    if len(keep) < 173:
                        base_d, base_r = D[:, ::4][:, cols], R[:, ::4][:, cols]
                        contrasts(criteria, layout, method, mode, f"{len(keep)} vs 173 states",
                                  base_d, base_r, sub, ranges[:, cols])
                    if step in (1.25, 0.625):
                        contrasts(criteria, layout, method, mode, f"{step} vs 2.5 deg",
                                  D[:, ::4].max(axis=1), None, sub.max(axis=1))
                    winner, col = np.unravel_index(np.argmax(sub), sub.shape)
                    max_per_station = sub.max(axis=1)
                    j, k = sites[winner], cols[col]
                    point = stations[j]
                    ow = point["hotspot"]
                    phi = angles[k]
                    dw = d[winner, k]
                    rr = ranges[winner, k]
                    profile = projection(local[j, keep], phi)
                    assert math.isclose(dw, scalar_damage(profile, scale[j]), rel_tol=1e-12)
                    if len(keep) == 173 and step in (2.5, 0.0):
                        ref = float(anchors[layout, method, mode]["weld_D"])
                        assert math.isclose(dw, ref, rel_tol=1e-10)
                        selections[method, mode].add((int(j), float(phi)))
                    desc = dict(layout_deg=layout, method=method, direction=mode, spacing_deg=step,
                                saved_states=len(keep), site_id=j+1, hotspot=ow, station=point["station"],
                                angle_deg=phi, thickness_mm=point["thickness_mm"], stress_range_MPa=rr,
                                weld_damage=dw, next_other_station_damage=np.partition(max_per_station, -2)[-2])
                    comparisons.append(dict(**desc, **competition(layout, mode, method, dw, anchors)))
                    if mode == "sector" and len(keep) == 173 and step in (2.5, 0.625):
                        for sidx, aidx in enumerate(np.argmax(sub, axis=1)):
                            g = sites[sidx]
                            row = stations[g]
                            points.append(dict(layout_deg=layout, method=method, spacing_deg=step,
                                               site_id=g+1, hotspot=row["hotspot"], station=row["station"],
                                               angle_deg=angles[cols[aidx]], stress_range_MPa=ranges[sidx, cols[aidx]],
                                               damage=max_per_station[sidx]))
    histories, point_contrasts = [], []
    for (method, mode), selected in selections.items():
        for j, phi in sorted(selected):
            row = stations[j]
            loc = dict(method=method, direction=mode, site_id=j+1,
                       hotspot=row["hotspot"], station=row["station"], angle_deg=phi,
                       thickness_mm=row["thickness_mm"])
            c = dict(**loc)
            for layout in SIDES:
                local, states = source[layout]
                profile = projection(local[j], phi)
                for state, value in zip(states, profile):
                    histories.append(dict(**loc, layout_deg=layout, sequence=state["sequence"],
                                          q=state["q"], stress_MPa=value))
                c[f"range_{layout}_MPa"] = np.ptp(profile)
                c[f"damage_{layout}"] = scalar_damage(profile, scale[j])
            c["range_change_percent"] = (c["range_225_MPa"]/c["range_45_MPa"] - 1)*100
            c["damage_change_percent"] = (c["damage_225"]/c["damage_45"] - 1)*100
            point_contrasts.append(c)
    out.mkdir(parents=True, exist_ok=True)
    write(out/"Weld_critical_points.csv", point_contrasts)
    write(out/"Sampling_effects.csv", criteria)
    write(out/"Weld_control_and_sampling.csv", comparisons)
    write(out/"Weld_station_maxima.csv", points)
    write(out/"Weld_selected_histories.csv", histories)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=ROOT.parent)
    parser.add_argument("--output", type=Path, default=ROOT/"Results")
    args = parser.parse_args()
    run(args.data_root, args.output)

