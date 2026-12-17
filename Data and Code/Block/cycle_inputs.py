"""State matching, fixed-point stress recovery and contact area integration."""
import math
from collections import defaultdict

import numpy as np

from histories import check, rows


def time_axis(folder, layout):
    def load(path, column):
        index = {}
        for r in rows(folder/path):
            if int(r["layout_deg"]) != layout:
                continue
            i = int(r[column])
            check(i not in index, "Repeated state")
            index[i] = (r["step"], int(r["frame"]), float(r["step_time"]), float(r["q"]))
        return index

    bolts = load("Bolt_Response/Inputs/States.csv.gz", "state")
    weld = load("Weld_Response/Data/States.csv", "sequence")
    check(0 in bolts and len(bolts) > 3, "No installed state")
    ends = [0, 46, 132, 218]
    check(sorted(bolts) == [0]+list(range(46, 219)), "Reference states")
    check(sorted(weld) in (sorted(bolts), list(range(46, 219))), "Reference weld states")
    check([bolts[i][-1] for i in ends] == [0., 5., -5., 5.], "Reference extrema")
    for i, y in weld.items():
        x = bolts[i]
        check(x[:2] == y[:2] and np.allclose(x[2:], y[2:], rtol=0., atol=1e-12), "State alignment")
    extrema = ends[1:]
    start, stop = extrema[0], extrema[-1]
    q = np.array([bolts[i][-1] for i in range(start, stop+1)])
    windows = {}
    for k in range(len(extrema)//2):
        a, b, c = [j-start for j in extrema[2*k:2*k+3]]
        check(np.all(np.diff(q[a:b+1]) < 0) and np.all(np.diff(q[b:c+1]) > 0), "Branch order")
        windows[f"descending_{k+1}"] = (a, b)
        windows[f"ascending_{k+1}"] = (b, c)
        windows[f"cycle_{k+1}"] = (a, c)
    return start, q, windows, {i: bolts[i][-1] for i in ends}


def raw_sections(folder, layout, start, size):
    sections, labels = {}, {}
    for group, n in (("main", 240), ("side", 720)):
        sections[group] = np.full((n, size, 3), np.nan)
        labels[group] = {}
    for r in rows(folder/"Bolt_Response/Inputs/Sections.csv.gz"):
        i = int(r["state"])-start
        if not 0 <= i < size or int(r["layout_deg"]) != layout:
            continue
        group = r["bolt"].split("_")[0]
        idx = int(r["element"])-1
        check(0 <= idx < len(sections[group]) and int(r["ip"]) == 1, "Section key")
        label = (r["bolt"]+" element "+r["element"], r["instance"], idx+1, 1, "")
        check(labels[group].setdefault(idx, label) == label, "Section identity")
        dest = sections[group][idx, i]
        check(np.isnan(dest[0]), "Duplicate section state")
        dest[:] = r["SF1_N"], r["SM1_Nmm"], r["SM2_Nmm"]
    for group, x in sections.items():
        check(np.isfinite(x).all(), "Incomplete sections")
        labels[group] = [labels[group][i] for i in range(len(x))]
    return sections, labels


def raw_welds(folder, layout, start, size):
    stations = list(rows(folder/"Weld_Response/Data/Stations.csv"))
    check([int(r["site_id"]) for r in stations] == list(range(1, 2809)), "Station order")
    x = np.full((len(stations), size, 3), np.nan)
    for r in rows(folder/f"Weld_Response/Data/Weld_tensors_{layout}.csv.gz"):
        i = int(r["sequence"])-start
        if not 0 <= i < size:
            continue
        j = int(r["site_id"])-1
        check(0 <= j < len(x) and np.isnan(x[j, i, 0]), "Weld key")
        x[j, i] = r["sigma_nn_MPa"], r["sigma_tt_MPa"], r["tau_nt_MPa"]
    check(np.isfinite(x).all(), "Incomplete weld tensors")
    return x, stations


class Population:
    def __init__(self, data, name, params):
        self.name = name
        self.bolt = name in ("main", "side")
        if self.bolt:
            self.raw = data[0][name]
            self.labels = data[1][name]
            props = params[name, "W3"]["effective_section"]
            self.angles = np.arange(-180., 180., 2.5)
            a, z = props["fatigue_As_mm2"], props["fatigue_Zs_mm3"]
            theta = np.deg2rad(self.angles)
            self.proj = np.stack((np.full_like(theta, 1/a), np.sin(theta)/z, -np.cos(theta)/z))
            self.factor = np.ones(len(self.raw))
        else:
            method, mode = name.split("_")
            ids = [i for i, r in enumerate(data[1]) if r["method"] == method]
            check(len(ids) == {"DNV": 1396, "IIW": 1412}[method], "Weld domain")
            stations = [data[1][i] for i in ids]
            self.raw = data[0][ids]
            self.labels = [(r["hotspot"]+" station "+r["station"], r["instance"], "", "",
                            int(r["site_id"])) for r in stations]
            self.angles = np.arange(-60., 60.1, 2.5) if mode == "sector" else np.array([0.])
            theta = np.deg2rad(self.angles)
            c, s = np.cos(theta), np.sin(theta)
            self.proj = np.stack((c*c, s*s, 2*s*c))
            t = np.array([float(r["thickness_mm"]) for r in stations])
            weld = params["weld", "D"]
            self.factor = np.maximum(1., t/weld["reference_thickness_mm"])**weld["thickness_exponent"]
        self.total = len(self.labels)*len(self.angles)

    def point(self, i):
        loc, j = divmod(int(i), len(self.angles))
        label, inst, el, ip, site = self.labels[loc]
        return dict(location=label, instance=inst, element=el, ip=ip, site_id=site, angle_deg=self.angles[j])

    def stress(self, i):
        loc, j = divmod(int(i), len(self.angles))
        return np.einsum("ij,j->i", self.raw[loc], self.proj[:, j])

    def index(self, label, angle):
        loc, = [i for i, x in enumerate(self.labels) if x[0] == label]
        return loc*len(self.angles) + int(np.flatnonzero(self.angles == angle).item())

    def multiplier(self, i):
        return self.factor[i//len(self.angles)]


def contact(folder, layout, endpoints):
    """Use every FLX tributary area in the denominator, including undefined gaps."""
    sectors = defaultdict(list)
    seen = defaultdict(set)
    geometry = {}
    for r in rows(folder/"Bolt_Response/Inputs/Contact.csv.gz"):
        if int(r["layout_deg"]) != layout:
            continue
        i, node = int(r["state"]), int(r["node"])
        check(i in endpoints and node not in seen[i], "Contact state or node")
        seen[i].add(node)
        x, y, area = (float(r[k]) for k in ("x_mm", "y_mm", "area_mm2"))
        check(geometry.setdefault(node, (x, y, area)) == (x, y, area) and area > 0, "FLX geometry")
        pitch = 15*int((math.degrees(math.atan2(y, x)) % 360)//15)
        gap = float(r["COPEN_mm"]) if r["COPEN_mm"] else None
        pressure = float(r["CPRESS_MPa"])
        check(math.isfinite(pressure) and (gap is None or math.isfinite(gap)), "Contact field")
        for sector in ("all", str(pitch)):
            sectors[i, sector].append((area, gap, pressure))
    check(len(geometry) == 5358 and all(seen[i] == geometry.keys() for i in endpoints), "FLX nodes")
    result = []
    for k, (i, q) in enumerate(endpoints.items()):
        for sector in ["all"] + [str(a) for a in range(0, 360, 15)]:
            items = sectors[i, sector]
            total = math.fsum(a for a, g, p in items)
            valid = math.fsum(a for a, g, p in items if g is not None)
            opened = math.fsum(a for a, g, p in items if g is not None and g > 1e-4 and p <= 1e-3)
            result.append(dict(layout_deg=layout, endpoint=k, state=i, q=q, pitch_start_deg=sector,
                               nodes=len(items), area_mm2=total, covered_pct=100*valid/total,
                               open_mm2=opened, open_pct=100*opened/total,
                               max_gap_mm=max((g for a, g, p in items if g is not None), default=""),
                               max_pressure_MPa=max(p for a, g, p in items)))
    return result, geometry
