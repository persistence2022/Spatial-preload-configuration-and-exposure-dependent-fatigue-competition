import argparse
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
import os


def require(condition, field):
    if not condition:
        raise ValueError(field)


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def source(path):
    return json.loads(path.read_text(encoding='utf-8-sig'), parse_float=Decimal)


def by(rows, *names):
    terms = {tuple(row[f] for f in names): row for row in rows}
    require(len(terms) == len(rows), 'Repeated keys in ' + ', '.join(names))
    return terms


def decimal(q):
    return Decimal(q.numerator) / Decimal(q.denominator)


def save(path, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def records(path, definition, case):
    raw = defaultdict(list)
    digest = hashlib.sha256()
    with gzip.open(path / (definition['path'] + '.gz'), 'rb') as stream:
        for line in stream:
            digest.update(line)
            c = json.loads(line)
            if c['scenario'] != 'EC3':
                continue
            value = c['values']
            require(c['case_label'] == case and c['mean_model'] == 'none', 'EC3 input')
            require(value[0] > 0 and value[7] > 0, 'Cycle weight or cutoff')
            active = value[6] >= value[7]
            require(active == c['active'] == (value[-1] > 0), 'EC3 activity')
            raw[c['point_id']].append((
                c['family'], c['cycle_index'], c['start_state']['state_id'],
                c['end_state']['state_id'], value[0], value[6], value[7], active))
    require(digest.hexdigest() == definition['sha256'], 'Cycle source digest')
    return raw


def contrasts(root):
    base = root / 'raw_sources'
    sources = source(base / 'cycle_source_contract.json')
    points = by(table(root / 'selected_material_point_activation.csv'), 'comparison', 'point_id')
    contrasts = []
    for layout in ('spatial000', 'spatial180'):
        cases = {}
        for field in sources[layout]:
            name = field['path'].split('_')[0]
            cases[name] = records(base / layout, field, name)
        reference, spatial = cases['uniform'], cases[layout]
        expected = {int(i) for label, i in points if label == layout}
        require(set(reference) == set(spatial), 'Common EC3 comparison population')
        changed = {pid for pid in reference if any(c[-1] for c in reference[pid]) != any(c[-1] for c in spatial[pid])}
        require(changed == expected, 'Selected EC3 material points')
        changes = {}
        for pid in sorted(expected):
            row = points[layout, str(pid)]
            key = tuple(json.loads(row['material_key']))
            require(key not in changes and key[0] == row['bolt_id'], 'Material identity')
            u, v = reference[pid], spatial[pid]
            require(all(q[0] == row['family'] for q in u + v), 'Bolt population')
            require((len(u), len(v)) == (int(row['cycle_rows0']), int(row['cycle_rows1'])), 'Cycle counts')
            flags = ''.join('+' if any(c[-1] for c in series) else '0' for series in (u, v))
            require(flags in ('+0', '0+') and flags == row['damage_category'], 'Change from uniform reference')
            changes[key] = (flags, sorted(u))
        contrasts.append(changes)
    left, right = contrasts
    shared = left.keys() & right.keys()
    require(all(left[k] == right[k] for k in shared), 'Shared uniform cycles or change directions')
    return {key: left[key][0][::-1] if key in left else right[key][0] for key in left.keys() ^ right.keys()}


def activity(assets, bolts, ledger):
    directory = assets / '14_循环激活机制'
    changes = contrasts(directory)
    counts = Counter((key[0], direction) for key, direction in changes.items())
    require(all((k[0],) in bolts for k in changes), 'Unknown bolt')
    for row in table(directory / 'main_bolt_azimuth.csv'):
        bolt = bolts[row['bolt_id'],]
        for source_tag, target in [('spatial000', '45'), ('spatial180', '225')]:
            require(Decimal(row[source_tag + '_nominal_N']) == Decimal(bolt['command' + target + '_N']), 'Command')
    per_bolt = []
    for (label,), bolt in sorted(bolts.items()):
        population = bolt['group']
        x, y = (Decimal(bolt[f'command{a}_N']) for a in (45, 225))
        dx = 'lower' if y < x else 'higher' if y > x else 'unchanged'
        diff = Decimal(bolt['SF1_225_N']) - Decimal(bolt['SF1_45_N'])
        require(diff == Decimal(bolt['saved_delta_N']), 'Retained preload')
        on, off = counts[label, '0+'], counts[label, '+0']
        per_bolt.append(dict(population=population, bolt=label, command=dx,
                             prescribed_45_N=x, prescribed_225_N=y, retained_change_N=diff,
                             gain=on, loss=off, changed=on + off))
    grouped = []
    for population in ('main', 'side'):
        sub = [b for b in per_bolt if b['population'] == population]
        direct = ledger[population, 'EC3']['zero_categories']
        for heading, direction in [('gain', '0+'), ('loss', '+0')]:
            require(sum(b[heading] for b in sub) == direct[direction], 'Spatial activity totals')
        for command in ('lower', 'higher', 'unchanged'):
            selected = [b for b in sub if b['command'] == command]
            if not selected:
                continue
            grouped.append(dict(population=population, command=command, bolts=len(selected),
                                bolts_with_changes=sum(b['changed'] > 0 for b in selected),
                                gain=sum(b['gain'] for b in selected), loss=sum(b['loss'] for b in selected),
                                changed=sum(b['changed'] for b in selected),
                                max_absolute_retained_change_N=max(abs(b['retained_change_N']) for b in selected)))
    total = len(changes)
    unchanged = sum(g['changed'] for g in grouped if g['command'] == 'unchanged')
    share = [dict(unchanged_command_changes=unchanged, total_changes=total,
                  unchanged_command_share=decimal(Fraction(unchanged, total)))]
    return per_bolt, grouped, share

def peak_locations(assets, bolts, ledger):
    path, = (assets / '05_继承图表与源数据').rglob('000_to_180_primary.json')
    peaks = by(source(path), 'population', 'resistance')
    require(peaks.keys() == ledger.keys(), 'Population definitions')
    rows = []
    damages = {}
    for (group, curve), item in sorted(peaks.items()):
        match = ledger[group, curve]
        for angle, order, state in [(45, 'before', 'L0'), (225, 'after', 'L1')]:
            peak = item['D_' + order]
            damages[angle, group, curve] = Fraction(peak)
            require(abs(match['Dg_' + state] / peak - 1) < Decimal('1e-13'), 'Peak damage')
            winners = item['saved_MATLAB_selected_witnesses_' + order]
            require(winners == match['CSV_exact_controllers_' + state], 'Peak locations')
            for point in winners:
                row = dict(layout_deg=angle, population=group, curve=curve, damage=peak,
                           site=point[0], direction_deg=point[-1], instance='', element='',
                           integration_point='', weld_station='', bolt_azimuth_deg='',
                           prescribed_N='', retained_N='')
                if group.startswith('weld'):
                    row.update(weld_station=point[1])
                else:
                    f = bolts[point[0],]
                    row.update(instance=point[1], element=point[2], integration_point=point[3],
                               bolt_azimuth_deg=f['angle_deg'] if f['group'] == 'main' else '',
                               prescribed_N=f[f'command{angle}_N'], retained_N=f[f'SF1_{angle}_N'])
                rows.append(row)
    return rows, damages


def group(values):
    return '+'.join(g for g, d in zip(('main', 'side', 'weld'), values) if d == max(values))


def tie(x, y):
    return abs(x - y) / (x + y)


def classification(layouts):
    a, b = layouts
    population_radii = [tie(*sorted(z)[-2:]) for z in layouts]
    group_radii = [tie(max(z[:2]), z[2]) for z in layouts]
    gain = max(b) / max(a)
    ratio = (max(b[:2]) / b[2]) / (max(a[:2]) / a[2])
    bound = Fraction(1, 10)
    results = []
    for multipliers in itertools.product((1 - bound, 1 + bound), repeat=6):
        u, v = [[z * k for z, k in zip(values, factors)] for values, factors in
                [(a, multipliers[:3]), (b, multipliers[3:])]]
        results.append((group(u), group(v), max(v) / max(u)))
    labels = {(r[0], r[1]) for r in results}
    gains = [r[2] for r in results]
    require((len(labels) == 1) == (min(population_radii) > bound), 'Population stability')
    delta = min(group_radii)
    return dict(main_45=decimal(a[0]), side_45=decimal(a[1]), weld_45=decimal(a[2]),
                main_225=decimal(b[0]), side_225=decimal(b[1]), weld_225=decimal(b[2]),
                control_45=group(a), control_225=group(b), bolt_to_weld_gain=decimal(ratio),
                joint_gain=decimal(gain), joint_change_percent=decimal(100 * (gain - 1)),
                bolt_weld_tie_45=decimal(group_radii[0]), bolt_weld_tie_225=decimal(group_radii[1]),
                bolt_weld_tie_min=decimal(delta), exact_tie_numerator=delta.numerator,
                exact_tie_denominator=delta.denominator, group_tie_min=decimal(min(population_radii)),
                both_group_labels_stable_10pct=int(min(population_radii) > bound),
                both_bolt_weld_labels_stable_10pct=int(delta > bound),
                joint_gain_min_10pct=decimal(min(gains)), joint_gain_max_10pct=decimal(max(gains)))


def resistance(assets, peaks):
    definitions = table(assets / '02_分析代码与数据' / 'data' / 'spatial_resistance_competition_36.csv')
    original = by(definitions, 'layout', 'resistance', 'weld_definition')
    rows = []
    assignments = [('EC3', 'EC3'), ('F1', 'F1'), ('W3', 'W3'), ('W3', 'F1'), ('F1', 'W3')]
    for main, side in assignments:
        for weld in ('weld_DNV_sector', 'weld_DNV_normal', 'weld_IIW_sector', 'weld_IIW_normal'):
            layouts = []
            for angle in (45, 225):
                x, y = [original[f'weak_{angle}_deg', curve, weld] for curve in (main, side)]
                m, s, w = Fraction(x['main_D']), Fraction(y['side_D']), Fraction(x['weld_D'])
                require(w == Fraction(y['weld_D']), 'Weld demand')
                for g, f, d in [('main', main, m), ('side', side, s), (weld, 'characteristic', w)]:
                    require(abs(d / peaks[angle, g, f] - 1) <= Fraction(1, 10**14), 'Damage source')
                layouts.append((m, s, w))
            rows.append(dict(main_curve=main, side_curve=side, weld_definition=weld, **classification(layouts)))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assets = Path(__file__).resolve().parents[1] / 'Research_Assets'
    if os.name == 'nt' and assets.drive.endswith(':') and not str(assets).startswith('\\\\?\\'):
        assets = Path('\\\\?\\' + str(assets))
    ledger_path, = (assets / '05_继承图表与源数据').rglob('Fig_spatial_preload_zero_and_positive_damage_source_spatial.json')
    ledger = by(source(ledger_path), 'population', 'resistance')
    bolts = by(table(assets / '11_空间预紧实测分析' / 'spatial_retained_matched_points.csv'), 'bolt_id')
    require(len(bolts) == 96, 'Bolt count')
    with localcontext() as ctx:
        ctx.prec = 40
        per_bolt, grouped, share = activity(assets, bolts, ledger)
        positions, peaks = peak_locations(assets, bolts, ledger)
        cases = resistance(assets, peaks)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, data in [('bolt_activity', per_bolt), ('activity_by_command', grouped),
                       ('unchanged_share', share), ('peak_locations', positions),
                       ('resistance_assignments', cases)]:
        save(args.output / (name + '.csv'), data)


if __name__ == '__main__':
    main()

