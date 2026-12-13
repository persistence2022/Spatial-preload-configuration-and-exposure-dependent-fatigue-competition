"""Compute joint-level hotspot intervals from the exact population envelopes."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import argparse
import csv
import json


def read_table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def population_lines(directory):
    groups = defaultdict(list)
    for row in read_table(directory / 'Exact_active_segments.csv'):
        key = row['job'], row['branch'], row['population'], row['scenario']
        a, b = (Fraction(int(row['coefficient_' + term + '_integer']),
                         int(row['common_denominator'])) for term in ('intercept', 'slope'))
        point = json.dumps(json.loads(row['fixed_point']), sort_keys=True, separators=(',', ':'))
        group = 'weld' if row['population'].startswith('weld') else row['population']
        groups[key].append((a, b, group, point))
    return groups


def winners(lines, weight):
    peak = max(a + b * weight for a, b, _, _ in lines)
    return {(group, point) for a, b, group, point in lines if a + b * weight == peak}


def breakpoints(lines):
    knots = {Fraction(0), Fraction(1)}
    for (a, b, _, _), (c, d, _, _) in combinations(lines, 2):
        if b == d:
            continue
        value = (c - a) / (b - d)
        if 0 < value < 1 and all(x + y * value <= a + b * value for x, y, _, _ in lines):
            knots.add(value)
    return sorted(knots)


def hotspot_intervals(directory):
    groups = population_lines(directory)
    indexed = defaultdict(list)
    for row in read_table(directory / 'Population_control_intervals.csv'):
        key = row['job'], row['branch'], row['resistance'], row['weld_definition']
        indexed[key].append(row)
    for key in sorted(indexed):
        job, branch, resistance, weld = key
        lines = (groups[job, branch, 'main', resistance]
                 + groups[job, branch, 'side', resistance] + groups[job, branch, weld, 'D'])
        knots = breakpoints(lines)
        for row in indexed[key]:
            lower, upper = (Fraction(row['lambda_' + edge + '_exact']) for edge in ('start', 'end'))
            point = json.dumps(json.loads(row['winning_fixed_point']), sort_keys=True, separators=(',', ':'))
            if (any(lower < x < upper for x in knots)
                    or winners(lines, (lower + upper) / 2) != {(row['controlling_group'], point)}):
                raise ValueError('Inconsistent joint interval for ' + str(key))
        for lower, upper in zip(knots, knots[1:]):
            (winner,) = winners(lines, (lower + upper) / 2)
            population, point = winner
            yield dict(nominal_main_ratio=indexed[key][0]['retention'], branch=branch,
                       bolt_curve=resistance, weld_direction='sector' if weld == 'weld' else 'fixed normal',
                       source_fraction_from=float(lower), source_fraction_to=float(upper),
                       from_exact=str(lower), to_exact=str(upper),
                       lower_endpoint_tie=int(len(winners(lines, lower)) > 1),
                       upper_endpoint_tie=int(len(winners(lines, upper)) > 1),
                       controlling_population=population,
                       material_point=point)


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables', type=Path, default=folder.parent / 'Numerical_Tables')
    parser.add_argument('--output', type=Path, default=folder / 'Results' / 'joint_hotspots.csv')
    args = parser.parse_args()
    records = list(hotspot_intervals(args.tables))
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)


if __name__ == '__main__':
    main()

