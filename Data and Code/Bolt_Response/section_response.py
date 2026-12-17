import argparse
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MONITORS = {('main_16', 160): 0.0, ('main_04', 40): -142.5, ('side_59', 590): 57.5}
LEGS = list(range(46, 219))
COARSE = sorted(set(range(0, 87, 4)) | set(range(86, 173, 4)) | {86, 172})
EXTREMES = [0, 86, 172]
GRID = [('full', 173, 2.5), ('finer_angle', 173, 1.25),
        ('decimated', len(COARSE), 2.5), ('three_peaks', 3, 2.5), ('axial_only', 173, None)]


def read(name):
    with gzip.open(ROOT / 'Inputs' / (name + '.csv.gz'), 'rt', newline='', encoding='ascii') as f:
        yield from csv.DictReader(f)


def save(folder, name, data):
    with (folder / (name + '.csv')).open('w', encoding='ascii', newline='') as f:
        w = csv.DictWriter(f, fieldnames=data[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def states():
    by_layout = defaultdict(dict)
    for line in read('States'):
        layout, i = int(line['layout_deg']), int(line['state'])
        assert i not in by_layout[layout]
        by_layout[layout][i] = (line['step'], int(line['frame']), int(line['increment']),
                               float(line['step_time']), float(line['q']))
    assert sorted(by_layout) == [45, 225] and by_layout[45] == by_layout[225]
    q = {i: x[-1] for i, x in by_layout[45].items()}
    assert sorted(q) == [0] + LEGS and [q[i] for i in (0, 46, 132, 218)] == [0, 5, -5, 5]
    return q


def contact(q):
    sectors = defaultdict(list)
    for x in read('Contact'):
        alpha = math.degrees(math.atan2(float(x['y_mm']), float(x['x_mm']))) % 360
        g = float(x['COPEN_mm']) if x['COPEN_mm'] else None
        p, a = float(x['CPRESS_MPa']), float(x['area_mm2'])
        for s in ('all', str(15 * int(alpha // 15))):
            sectors[int(x['layout_deg']), int(x['state']), s].append((x['node'], g, p, a))
    ans = []
    for (layout, i, s), rows in sectors.items():
        assert len({r[0] for r in rows}) == len(rows)
        if s == 'all':
            assert len(rows) == 5358 and sum(g is not None for n, g, p, a in rows) == 5289
        area = math.fsum(a for n, g, p, a in rows)
        valid = math.fsum(a for n, g, p, a in rows if g is not None)
        opened = math.fsum(a for n, g, p, a in rows if g is not None and g > 1e-4 and p <= 1e-3)
        ans.append(dict(layout_deg=layout, state=i, q=q[i], pitch_start_deg=s,
                        nodes=len(rows), area_mm2=area, covered_pct=100 * valid / area,
                        open_pct=100 * opened / area, max_gap_mm=max(g for n, g, p, a in rows if g is not None),
                        max_pressure_MPa=max(p for n, g, p, a in rows)))
    return sorted(ans, key=lambda a: (a['layout_deg'], a['state'],
                  -1 if a['pitch_start_deg'] == 'all' else int(a['pitch_start_deg'])))


def rainflow(history):
    previous = history[0]
    turning = [previous]
    direction = 0
    for value in history[1:]:
        if value == previous:
            continue
        rising = 1 if value > previous else -1
        if direction and rising != direction:
            turning.append(previous)
        previous, direction = value, rising
    if direction:
        turning.append(previous)
    stack = []
    ranges = []
    for value in turning:
        stack.append(value)
        while len(stack) >= 3:
            earlier = abs(stack[-2] - stack[-3])
            if abs(stack[-1] - stack[-2]) < earlier:
                break
            if len(stack) == 3:
                ranges.append((earlier, 0.5))
                del stack[0]
            else:
                ranges.append((earlier, 1.0))
                del stack[-3:-1]
    ranges.extend((abs(b - a), 0.5) for a, b in zip(stack, stack[1:]))
    return ranges


def damage(cycles, curve):
    knee, cutoff, coef1, coef2 = curve
    return math.fsum(n * (s ** 3 / coef1 if s >= knee else s ** 5 / coef2)
                     for s, n in cycles if s > 0 and s >= cutoff)


def factors(params, population):
    block = [t for t in params['definitions'] if t['population'] == population]
    section = block[0]['effective_section']
    assert all(r['effective_section'] == section for r in block)
    curves = {e['curve']: (e['knee_MPa'], e['cutoff_MPa'] or 0, 10 ** e['log10_A1'], 10 ** e['log10_A2'])
              for e in block}
    assert set(curves) == {'EC3', 'F1', 'W3'}
    return section['fatigue_As_mm2'], section['fatigue_Zs_mm3'], curves


def load(layout):
    histories = defaultdict(dict)
    for line in read('Sections'):
        if int(line['layout_deg']) != layout:
            continue
        k = line['bolt'], line['instance'], int(line['element']), int(line['ip'])
        i = int(line['state'])
        assert i not in histories[k]
        histories[k][i] = tuple(float(line[t]) for t in ['SF1_N', 'SM1_Nmm', 'SM2_Nmm'])
    assert len(histories) == 960 and all(sorted(a) == [0] + LEGS for a in histories.values())
    return histories


def analyse(layout, histories, params, q, records=None):
    monitors, maxima = [], {}
    for (bolt, instance, e, ip), by_state in histories.items():
        family = bolt.split('_')[0]
        area, modulus, curves = factors(params, family)
        series = [by_state[i] for i in LEGS]
        axial = [x[0] / area for x in series]

        def update(cycles, settings, angle):
            for curve, coef in curves.items():
                value = damage(cycles, coef)
                if records is not None and 'full' in settings:
                    records[family, bolt, instance, e, ip, angle, curve] = value
                for setting in settings:
                    k = family, setting, curve
                    if k not in maxima or value > maxima[k]['damage']:
                        maxima[k] = dict(bolt=bolt, instance=instance, element=e, ip=ip,
                                         angle_deg=angle, damage=value)

        update(rainflow(axial), ['axial_only'], None)
        for j in range(288):
            angle = -180 + j * 1.25
            s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
            hist = [a + (s * m1 - c * m2) / modulus for a, (f, m1, m2) in zip(axial, series)]
            cycles = rainflow(hist)
            if j % 2:
                update(cycles, ['finer_angle'], angle)
                continue
            update(cycles, ['full', 'finer_angle'], angle)
            update(rainflow([hist[i] for i in COARSE]), ['decimated'], angle)
            update(rainflow([hist[i] for i in EXTREMES]), ['three_peaks'], angle)
            if MONITORS.get((bolt, e)) == angle:
                hi, lo = hist.index(max(hist)), hist.index(min(hist))
                force, m1, m2 = [x - y for x, y in zip(series[hi], series[lo])]
                span = hist[hi] - hist[lo]
                bend = (s * m1 - c * m2) / modulus
                assert math.isclose(force / area + bend, span, rel_tol=1e-12)
                row = dict(layout_deg=layout, bolt=bolt, instance=instance, element=e, ip=ip,
                           angle_deg=angle, state_high=LEGS[hi], state_low=LEGS[lo],
                           q_high=q[LEGS[hi]], q_low=q[LEGS[lo]], signed_force_change_kN=force/1e3,
                           signed_M1_change_Nm=m1/1e3, signed_M2_change_Nm=m2/1e3,
                           axial_MPa=force/area, from_M1_MPa=s*m1/modulus, from_M2_MPa=-c*m2/modulus,
                           bending_MPa=bend, total_range_MPa=span)
                row.update({curve + '_damage': damage(cycles, coef) for curve, coef in curves.items()})
                monitors.append(row)
    assert len(monitors) == 3
    peaks = []
    for setting, states_used, angle_step in GRID:
        for family in ['main', 'side']:
            for curve in ['EC3', 'F1', 'W3']:
                p = maxima[family, setting, curve]
                ref = maxima[family, 'full', curve]
                peaks.append(dict(layout_deg=layout, setting=setting, points_per_history=states_used,
                                  spacing_deg=angle_step, group=family, curve=curve, **p,
                                  change_from_full_pct=100*(p['damage']/ref['damage']-1)))
    return monitors, peaks


def assess(peaks, folder):
    source = folder / 'Research_Assets' / '02_分析代码与数据' / 'data' / 'spatial_resistance_competition_36.csv'
    with source.open(encoding='utf-8-sig', newline='') as f:
        layouts = [x for x in csv.DictReader(f) if x['layout'] in ('weak_45_deg', 'weak_225_deg')]
    assert len(layouts) == 24
    scores = {(r['layout_deg'], r['setting'], r['group'], r['curve']): r['damage'] for r in peaks}
    joint = []
    for row in layouts:
        layout = 45 if row['layout'] == 'weak_45_deg' else 225
        curve = row['resistance']
        for scenario in ('full', 'finer_angle', 'axial_only'):
            main = scores[layout, scenario, 'main', curve]
            side = scores[layout, scenario, 'side', curve]
            weld = float(row['weld_D'])
            if scenario == 'full':
                assert all(math.isclose(actual, float(row[key]), rel_tol=1e-10)
                           for actual, key in ((main, 'main_D'), (side, 'side_D')))
            peak = max(main, side, weld)
            group = '+'.join(g for g, d in [('main', main), ('side', side), ('weld', weld)] if d == peak)
            joint.append(dict(layout_deg=layout, setting=scenario, curve=curve,
                              weld_definition=row['weld_definition'], main_damage=main,
                              side_damage=side, weld_damage=weld, maximum_damage=peak,
                              controlling_group=group))
    return joint


def run():
    arg = argparse.ArgumentParser()
    arg.add_argument('--data', type=Path, default=ROOT.parent)
    args = arg.parse_args()
    params = json.loads((args.data / 'Numerical_Tables' / 'Fatigue_parameters.json').read_text(encoding='utf-8-sig'))
    q = states()
    folder = ROOT / 'Results'
    folder.mkdir(exist_ok=True)
    save(folder, 'Contact_areas', contact(q))
    local, peaks = [], []
    for a in [45, 225]:
        sites, groups = analyse(a, load(a), params, q)
        local.extend(sites)
        peaks.extend(groups)
    save(folder, 'Fixed_fibres', local)
    save(folder, 'Group_maxima', peaks)
    save(folder, 'Joint_control', assess(peaks, args.data))


if __name__ == '__main__':
    run()

