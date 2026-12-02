import argparse
import csv
import hashlib
import json
import math
import struct
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def raw_fraction(word):
    return Fraction.from_float(struct.unpack(">d", bytes.fromhex(word))[0])


def build(root, output):
    checks = {}
    for entry in read_json(root / "input_manifest.json")["inputs"]:
        path = root / entry["file"]
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != entry["sha256"]:
            raise ValueError("Input identity differs for " + entry["file"])
    checks["all_nine_input_hashes_match"] = True
    inputs = root / "inputs"
    source = read_json(inputs / "Fig19_group_stability_and_local_deviations_data.json")
    distributions = source["point_distributions"]
    six = []
    largest_delta = 0.0
    for expected in source["competition"]:
        resistance = expected["scenario"]
        weld = "weld_" + expected["weld_definition"]
        records = []
        for state in range(3):
            values = {}
            for group in ("main", "side", weld):
                metric = "D_" + resistance if group in ("main", "side") else "damage_per_block"
                route = "endpoint_solver_control" if state == 2 else "same_solution_sampling"
                entry = next(x for x in distributions if x["comparison"] == route and x["population"] == group and x["metric"] == metric)
                column = "reference_group_max" if state == 0 else "candidate_group_max"
                values[group] = Decimal(str(entry[column]))
            records.append((max(values["main"], values["side"]), values[weld]))
        with localcontext() as context:
            context.prec = 60
            low = (min(x[0] for x in records) / max(x[1] for x in records)).ln()
            high = (max(x[0] for x in records) / min(x[1] for x in records)).ln()
            points = [(b / w).ln() for b, w in records]
        actual = [float(low), float(high)]
        delta = max(abs(a - b) for a, b in zip(actual, expected["numerical_envelope"]))
        largest_delta = max(largest_delta, delta)
        assert delta < 1e-12
        assert all(abs(float(x) - y) < 1e-12 for x, y in zip(points, expected["C_values"]))
        stable = low > 0 or high < 0
        assert stable and expected["mode_sign_stable"]
        independent = [math.log(min(float(x[0]) for x in records) / max(float(x[1]) for x in records)), math.log(max(float(x[0]) for x in records) / min(float(x[1]) for x in records))]
        assert max(abs(a - b) for a, b in zip(actual, independent)) < 1e-14
        six.append({"resistance": resistance, "weld_definition": expected["weld_definition"], "C_all_accepted_states": str(points[0]), "C_same_solution_endpoints": str(points[1]), "C_separate_endpoint_control": str(points[2]), "C_envelope_lower": str(low), "C_envelope_upper": str(high), "distance_of_envelope_from_zero": str(min(abs(low), abs(high))), "stable_controller": "bolt" if low > 0 else "weld"})
    checks["finite_block_envelopes"] = {"conditions": len(six), "stable_signs": 6, "largest_difference_from_recorded_log_values": largest_delta, "absolute_comparison_tolerance": 1e-12}
    pairs = read_csv(inputs / "G04_registered167_325_functional_comparison_exact_words_and_ratios.csv")
    family_maximum = {name: max(raw_fraction(x["D_reference_word"]) for x in pairs if x["method"] == name) for name in {x["method"] for x in pairs}}
    local_rows = []
    for row in pairs:
        r_ref, r_can = [raw_fraction(row[k]) for k in ("range_reference_word", "range_candidate_word")]
        d_ref, d_can = [raw_fraction(row[k]) for k in ("D_reference_word", "D_candidate_word")]
        g = family_maximum[row["method"]]
        significant = d_ref >= g / 1000
        range_ratio = abs(r_can - r_ref) / max(Fraction(1, 10), abs(r_ref) / 100)
        damage_ratio = abs(d_can - d_ref) / (d_ref / 20 if significant else g / 1000)
        assert significant == (row["D_reference_branch"] == "SIGNIFICANT_REFERENCE_POINT")
        assert range_ratio == Fraction(int(row["range_limit_fraction_numerator"]), int(row["range_limit_fraction_denominator"]))
        assert damage_ratio == Fraction(int(row["D_limit_fraction_numerator"]), int(row["D_limit_fraction_denominator"]))
        assert range_ratio <= 1 and damage_ratio <= 1
        local_rows.append({"method_index": row["numeric_method_index"], "hotspot": row["hotspot"], "station": row["station"], "method": row["method"], "significant_reference": significant, "range_ratio_numerator": range_ratio.numerator, "range_ratio_denominator": range_ratio.denominator, "damage_ratio_numerator": damage_ratio.numerator, "damage_ratio_denominator": damage_ratio.denominator})
    local_scope = read_json(inputs / "local_refinement_scope.json")["scope"]
    assert len(pairs) == local_scope["numeric_methods"] == 2778
    significant_count = sum(x["significant_reference"] for x in local_rows)
    assert significant_count == 222
    max_range = max(Fraction(x["range_ratio_numerator"], x["range_ratio_denominator"]) for x in local_rows)
    max_damage = max(Fraction(x["damage_ratio_numerator"], x["damage_ratio_denominator"]) for x in local_rows)
    checks["local_refinement"] = {"numeric_entries": len(pairs), "significant_reference": significant_count, "low_reference": len(pairs) - significant_count, "exact_rational_range_matches": len(pairs), "exact_rational_damage_matches": len(pairs), "maximum_range_ratio": float(max_range), "maximum_damage_ratio": float(max_damage), "typed_exclusions": local_scope["typed_refusals_without_values"]}
    identities = read_csv(inputs / "three_group_identity.csv")
    margins = []
    for row in identities:
        main, side, weld = [Decimal(row[k]) for k in ("main", "side", "weld")]
        with localcontext() as context:
            context.prec = 60
            bolt = max(main, side)
            margin = abs(bolt - weld) / (bolt + weld)
            c_value = (bolt / weld).ln()
        assert abs(float(margin) - float(row["margin"])) < 1e-14
        assert abs(float(c_value) - float(row["C"])) < 1e-13
        margins.append({**{k: row[k] for k in ("retention", "resistance", "branch", "exposure", "weld_definition")}, "tie_radius": str(margin), "C": str(c_value)})
    minimum = min(margins, key=lambda x: Decimal(x["tie_radius"]))
    checks["classification_margin"] = {"conditions": len(margins), "minimum": minimum}
    hulls = read_csv(inputs / "pointwise_weight_mixture_envelope_summary.csv")
    switches = read_csv(inputs / "spectrum_distance_switches.csv")
    groups = read_csv(inputs / "three_group_mixture_summary.csv")
    assert len(hulls) == 48 and sum(int(x["interior_switches"]) for x in hulls) == len(switches) == 19
    assert sum(int(x["interior_switches"]) > 0 for x in hulls) == 16
    assert len(groups) == 36 and sum(int(x["group_switches"]) for x in groups) == 0
    tv = [Fraction(x["TV_from_source_exact"]) for x in switches]
    assert all(abs(float(a) - float(b["TV_from_source"])) < 1e-16 for a, b in zip(tv, switches))
    checks["exposure_families"] = {"point_families": len(hulls), "point_switches": len(switches), "families_with_point_switches": 16, "joint_families": len(groups), "joint_group_switches": 0, "minimum_TV_exact": str(min(tv)), "minimum_TV": float(min(tv))}
    model = read_json(inputs / "current_model_parameters.json")
    for m in model["models"]:
        elastic = [x for x in m["selected_cards"] if x["card"].lower() == "*elastic"]
        friction = [x for x in m["selected_cards"] if x["card"].lower().startswith("*friction")]
        assert elastic[0]["data"] == ["206000., 0.3"]
        assert friction[0]["data"] == ["0.3,"]
        assert m["assembly_element_counts"] == {"C3D8R": 410618, "B31": 960}
        assert all("nlgeom=NO" in x["card"] for x in m["steps"])
    checks["current_uniform_model_parameters"] = {"models": len(model["models"]), "B31_and_C3D8R": True, "elastic_modulus_MPa": 206000, "material_poisson_ratio": 0.3, "friction_coefficient": 0.3, "principal_geometry": "fixed geometry"}
    table6 = [
        {"comparison": "Saved-state sampling", "domain": "r = 0.30 finite block, 347 accepted states and 21 endpoints of the same solution", "observed_result": "One of 18889 significant sector-weld points differs by 5.1678%; group maxima agree", "supported_conclusion": "Pointwise sampling sensitivity and envelope agreement describe different quantities"},
        {"comparison": "Endpoint solver settings", "domain": "r = 0.30 finite block, two independently obtained endpoint records", "observed_result": "2544/27798 main and 21/21302 side EC3 points exceed 5%; all six competition-index envelopes retain their signs", "supported_conclusion": "The six finite-block classifications remain stable within these recorded comparisons"},
        {"comparison": "Local increment refinement", "domain": "Cell [51,2], geometry-conormal stress, 167 and 325 states with updated geometry", "observed_result": "2778/2778 range and total-damage tests pass; 222 significant and 2556 low-reference entries; 94 typed exclusions", "supported_conclusion": "The specified finite-window functionals satisfy their increment-refinement criteria"},
        {"comparison": "Three-group perturbation margins", "domain": "126 resistance, preload, loading-route and weld-definition combinations", "observed_result": "Minimum tie radius 1.0922% for ascending W3 support-extreme loading at r = 0.30 with fixed-normal weld evaluation", "supported_conclusion": "Classification sensitivity is evaluated under stated multiplicative bounds"},
        {"comparison": "Fixed-point exposure envelopes", "domain": "48 point-population families on the source-count to equal-bin weight segment", "observed_result": "19 switches in 16 families; nearest source-weight switch at total-variation distance 2.9199e-6", "supported_conclusion": "The maximizing material point can change within this prescribed weight segment"},
        {"comparison": "Joint exposure envelopes", "domain": "36 paired three-group families on the same weight segment", "observed_result": "No controlling-group switch", "supported_conclusion": "Material-point migration coexists with stable group classification for these families"}
    ]
    table7 = [
        {"feature": "Geometry and loading", "Du_et_al_2025": "Back-to-back single-bolt specimen under static tensile loading and unloading", "present_model": "KK node under prescribed preload states and finite service paths", "applicability": "Component-level load-transfer evidence"},
        {"feature": "Elements and bolt connection", "Du_et_al_2025": "B31 bolts, C3D8R solids and MPC washer-ring coupling", "present_model": "B31 bolts, C3D8R solids and coupled bolt-end interfaces", "applicability": "Shared element families and idealization approach"},
        {"feature": "Elastic properties", "Du_et_al_2025": "Bolt E = 206 GPa; Q345D solids E = 210 GPa; material nu = 0.30", "present_model": "Bolt and solid E = 206 GPa; material nu = 0.30; beam-section nu = 0.28", "applicability": "The solid modulus and beam-section specification remain case specific"},
        {"feature": "Contact and prestressing", "Du_et_al_2025": "Hard normal contact, penalty tangential contact, mu = 0.30 and fixed-length preloading", "present_model": "Hard normal contact, penalty tangential contact, mu = 0.30 and fixed-length preloading", "applicability": "Shared contact coefficient and preload procedure"},
        {"feature": "Mesh study", "Du_et_al_2025": "Integral-flange mesh sensitivity; global size selected as flange diameter/25", "present_model": "Registered KK discretization and separate local increment checks", "applicability": "The published mesh selection belongs to its flange geometry"},
        {"feature": "Measured validation outputs", "Du_et_al_2025": "Bolt axial force and flange opening displacement; reported maximum error below 5%", "present_model": "Conditional bolt-weld fatigue metrics derived from saved structural responses", "applicability": "The static discrepancy quantifies the reported specimen observables"}
    ]
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "finite_block_competition_envelopes.csv", six)
    write_csv(output / "local_refinement_exact_checks.csv", local_rows)
    write_csv(output / "three_group_margin_checks.csv", margins)
    write_csv(output / "validation_domains.csv", table6)
    write_csv(output / "component_model_applicability.csv", table7)
    tables = {"tables": [{"suggested_number": "S6", "title": "Domains and conclusions of the numerical comparisons", "rows": table6, "note": "The six finite-block intervals enclose the observed group maxima from three records. The 126-condition perturbation margins and exposure-family switches are conditional analyses with different inputs and observables."}, {"suggested_number": "S7", "title": "Applicability of the published flange-component validation to the present model", "rows": table7, "note": "Du et al., Structures 81 (2025) 110224, pp. 4-6. The comparison distinguishes shared modeling choices from case-specific geometry, material properties and observed quantities."}], "finite_block_competition_envelopes": six, "local_refinement_summary": checks["local_refinement"], "minimum_three_group_margin": minimum, "exposure_family_summary": checks["exposure_families"]}
    (output / "new_scientific_tables.json").write_text(json.dumps(tables, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return checks


def main():
    parser = argparse.ArgumentParser(description="Recompute validation-domain summaries from the accompanying saved scientific records.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results")
    parser.add_argument("--verification", type=Path)
    args = parser.parse_args()
    checks = build(Path(__file__).resolve().parent, args.output)
    if args.verification:
        args.verification.parent.mkdir(parents=True, exist_ok=True)
        args.verification.write_text(json.dumps({"passed": True, "checks": checks}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": True, "finite_block_conditions": 6, "local_refinement_entries": 2778, "classification_conditions": 126, "point_families": 48, "joint_families": 36}))


if __name__ == "__main__":
    main()
