"""Three-point rainflow counting and damage bounds for fixed histories."""
import math
from functools import lru_cache

import numpy as np

from histories import BOLT_CURVES, check


def rainflow(history):
    """Return (range, cycle weight) tuples and verify the total variation identity."""
    turns = []
    for val in history.tolist():
        if turns and val == turns[-1]:
            continue
        if len(turns) > 1 and (val > turns[-1]) == (turns[-1] > turns[-2]):
            turns[-1] = val
        else:
            turns.append(val)
    stack, pieces = [], []
    for value in turns:
        stack.append(value)
        while len(stack) >= 3 and abs(stack[-1]-stack[-2]) >= abs(stack[-2]-stack[-3]):
            r = abs(stack[-2]-stack[-3])
            if len(stack) == 3:
                pieces.append((r, .5))
                stack.pop(0)
            else:
                pieces.append((r, 1.))
                del stack[-3:-1]
    pieces.extend((abs(a-b), .5) for a, b in zip(stack[1:], stack))
    tv = math.fsum(abs(a-b) for a, b in zip(turns[1:], turns))
    check(math.isclose(math.fsum(r*w for r, w in pieces), tv/2, rel_tol=1e-12),
          "Rainflow range sum")
    return pieces


class Curve:
    def __init__(self, data):
        self.name = data["curve"]
        self.k = data["knee_MPa"]
        self.cutoff = data.get("cutoff_MPa") or 0.
        check(0 <= self.cutoff < self.k, "Cutoff above knee")
        logs = data["log10_A"] if self.name == "D" else (data["log10_A1"], data["log10_A2"])
        self.a, self.b = (10.**x for x in logs)
        self.c3 = max(1/self.a, self.k**2/self.b)
        self.c5 = max(1/self.b, 1/(self.k**2*self.a))

    def damage(self, cycles):
        return math.fsum(w * (r**3/self.a if r >= self.k else r**5/self.b)
                         for r, w in cycles if r >= self.cutoff)

    def bound(self, v):

        v2 = v*v
        result = np.minimum(v2*self.c5, self.c3)*v2*v
        if self.cutoff:
            result[v < self.cutoff*(1-1e-9)] = 0.
        return result


def excursion(q, stress, low, high):
    """Traverse one interpolated branch from high to low, then retrace to high."""
    a, b = np.searchsorted(q, low, side="right"), np.searchsorted(q, high)
    y = np.empty(b-a+2)
    y[0], y[-1] = np.interp([low, high], q, stress)
    y[1:-1] = stress[a:b]
    return np.concatenate((y[::-1], y[1:]))


def overlap(q, low, high):
    """Fractions of knot intervals traversed in one pass through each cell."""
    lengths = np.minimum(q[1:, None], high) - np.maximum(q[:-1, None], low)
    fractions = np.clip(lengths/np.diff(q)[:, None], 0., 1.)
    check(np.max(np.abs(np.diff(q) @ fractions - (high-low))) < 1e-11, "Cell interpolation")
    return fractions


def maximise(upper, ids, evaluate):
    """Evaluate exact histories until all remaining bounds lie below the incumbent."""
    valid = upper[ids].copy()
    check(np.isfinite(valid).all() and (valid >= 0).all(), "Invalid bound")
    best, winner, count = -1., None, 0
    while True:
        j = np.argmax(valid)
        remaining = valid[j]
        if remaining < best*(1-1e-9):
            break
        value = evaluate(ids[j])
        check(0 <= value <= remaining*(1+1e-8), "Damage bound exceeded")
        if value > best:
            best, winner = value, ids[j]
        valid[j] = -1.
        count += 1
    check(best > 0 and remaining < best, "Undefined peak")
    return winner, best, count, max(0., remaining)


def evaluate_group(layout, group, q_all, series, params, spectrum, peaks, cells, fibres):
    labels, angles, sig, subsets = series
    keys, lo, hi, counts = spectrum
    qmin, qmax = lo.min(), hi.max()
    laws = [Curve(params[group, name]) for name in (("D",) if group == "weld" else BOLT_CURVES)]
    check(np.isfinite(sig).all(), "Invalid stress history")

    def select(mode, route, qlo, qhi, law, upper, evaluate):
        exposure = {"source_counts": math.fsum(counts), "equal_bins": len(keys)}.get(route, 1)
        winners = {}
        for pop, ids in subsets.items():
            win, value, exact, omitted = maximise(upper, ids, evaluate)
            winners[pop] = win
            loc, instance, element, ip, site = labels[win//len(angles)]
            peaks.append(dict(layout_deg=layout, branch=mode, route=route, q_min=qlo, q_max=qhi,
                              population=pop, curve=law.name, peak_damage=value,
                              exposure=exposure, damage_per_excursion=value/exposure,
                              location=loc, instance=instance, element=element, ip=ip, site_id=site,
                              angle_deg=angles[win % len(angles)], points_total=len(ids),
                              exact_points=exact, screened_points=len(ids)-exact,
                              max_screened_damage_bound=omitted, screened_bound_over_peak=omitted/value))
        return winners


    ranges = np.ptp(sig, axis=1)
    tv = np.empty(len(sig))
    for i in range(0, len(sig), 512):
        x = sig[i:i+512]
        tv[i:i+len(x)] = np.abs(np.diff(x, axis=1)).sum(axis=1)
    for law in laws:
        bound = tv/2 * ranges**2 * law.c3
        select("record", "original_block", -5., 5., law, bound,
               lambda i: law.damage(rainflow(sig[i])))


    for mode, ix in (("descending", slice(86, None, -1)), ("ascending", slice(86, None))):
        q, s = q_all[ix], sig[:, ix]
        delta = np.abs(np.diff(s, axis=1))
        paths = [("full_retrace", -5., 5.), ("upper_trim", -5., qmax),
                 ("support", qmin, qmax)]
        paths.extend(("upper_scan", qmin, j/100) for j in range(370, 501))
        for route, low, high in paths:
            f = overlap(q, low, high).ravel()
            span = delta @ f
            for law in laws:
                select(mode, route, low, high, law, law.bound(span),
                       lambda i: law.damage(rainflow(excursion(q, s[i], low, high))))

        coverage = overlap(q, lo, hi)
        bounds = np.empty((len(laws), 2, len(sig)))
        for j in range(0, len(sig), 192):
            v = delta[j:j+192] @ coverage
            for k, law in enumerate(laws):
                u = law.bound(v)
                bounds[k, 0, j:j+len(v)] = u.sum(axis=1)
                bounds[k, 1, j:j+len(v)] = u @ counts

        @lru_cache(maxsize=64)
        def contributions(i):
            damages = np.empty((len(laws), len(lo)))
            for j, (a, b) in enumerate(zip(lo, hi)):
                cycles = rainflow(excursion(q, s[i], a, b))
                for k, law in enumerate(laws):
                    damages[k, j] = law.damage(cycles)
            return damages

        columns = cells[layout, mode]
        for k, law in enumerate(laws):
            for h, route in enumerate(("equal_bins", "source_counts")):
                weights = 1. if h == 0 else counts
                winners = select(mode, route, qmin, qmax, law, bounds[k, h],
                                 lambda i: math.fsum(contributions(i)[k]*weights))
                for pop, index in winners.items():
                    columns[f"{pop}_{law.name}_{route}"] = contributions(index)[k]

        if group == "main":
            for element, angle in ((40, -142.5), (160, -2.5), (210, -162.5)):

                z = next(j for j, r in enumerate(labels) if r[2] == element)
                i = z*len(angles) + np.flatnonzero(angles == angle).item()
                w3 = laws[0]
                check(w3.name == "W3", "Fixed-fibre resistance")
                y = contributions(i)[0]
                col = f"fixed_{labels[z][0].split()[0]}_W3"
                columns[col] = y
                ax = np.interp([qmin, qmax, 5.], q, s[i])
                fibres.append(dict(layout_deg=layout, branch=mode, curve=w3.name,
                                   location=labels[z][0], angle_deg=angle, cell_column=col,
                                   stress_q_min_MPa=ax[0], stress_q_max_MPa=ax[1],
                                   stress_pos5_MPa=ax[2], support_increment_MPa=ax[1]-ax[0],
                                   extension_increment_MPa=ax[2]-ax[1],
                                   original_block=w3.damage(rainflow(sig[i])),
                                   support=w3.damage(rainflow(excursion(q, s[i], qmin, qmax))),
                                   equal_bins=math.fsum(y), source_counts=math.fsum(y*counts)))
        contributions.cache_clear()
        del delta, bounds
