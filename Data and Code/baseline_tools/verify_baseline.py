"""Verify the packaged numerical inputs or a completed local reproduction.

Python standard library only. This checker never changes scientific assets.
"""
from pathlib import Path
import argparse
import collections
import csv
import hashlib
import json
import struct
from fractions import Fraction

HERE = Path(__file__).resolve().parent


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        return next(reader), list(reader)


def verify_retained_words(root):

    base = root / "11_空间预紧实测分析"
    with (base / "spatial_retained_cut_fields.csv").open(encoding="utf-8-sig", newline="") as f:
        selected = list(csv.DictReader(f))
    with (base / "source_snapshots/selected_original_SF_records.csv").open(encoding="utf-8-sig", newline="") as f:
        original = list(csv.DictReader(f))
    index = {(r["orientation_deg"], r["source_csv_line"]): r for r in original}
    assert len(index) == len(original) == len(selected) == 192
    for row in selected:
        src = index[(row["orientation_deg"], row["source_csv_line"])]
        for field in ("instance", "element", "integration_point", "frame"):
            assert row[field] == src[field], (field, row, src)
        assert src["step"] == "Step-4" and Fraction(src["time"]) == 1 and src["field"] == "SF"
        labels = src["component_labels"].split(";")
        decimal_word = src["values"].split(";")[labels.index("SF1")]
        value = Fraction(struct.unpack(">f", bytes.fromhex(row["SF1_binary32_be"]))[0])
        assert value == Fraction(decimal_word) == Fraction(row["SF1_N"]) == Fraction(row["SF1_original_decimal"])
    groups = []
    for group, n, expected in (("main", 24, Fraction(-191, 768)), ("side", 72, Fraction(5, 768))):
        aa = [Fraction(r["SF1_N"]) for r in selected if r["group"] == group and r["orientation_deg"] == "45"]
        bb = [Fraction(r["SF1_N"]) for r in selected if r["group"] == group and r["orientation_deg"] == "225"]
        assert len(aa) == len(bb) == n
        delta = (sum(bb) - sum(aa)) / n
        assert delta == expected
        maximum = max(abs(b - a) for a, b in zip(sorted(aa), sorted(bb)))
        groups.append({"group": group, "records_per_configuration": n,
                       "mean_difference_N_exact": str(delta), "maximum_sorted_difference_N_exact": str(maximum)})
    return {"passed": True, "saved_binary32_words": 192, "original_selected_records": 192,
            "groups": groups, "source_scope": "Packaged selected records and retained binary32 words"}


def verify(root, manifest, mode="source", cycle_dir=None):
    root = Path(root).resolve()
    checks = []
    entries = manifest["files"] if mode == "source" else manifest["expected_csvs"]
    for item in entries:
        path = (root / item["path"]).resolve()
        assert path.is_relative_to(root), "A manifest entry escapes the asset root"
        assert path.is_file(), str(path)
        actual = sha(path)
        assert actual == item["sha256"], (item["path"], actual, item["sha256"])
        checks.append({"path": item["path"], "sha256": actual})
    report = {"passed": True, "mode": mode, "sha256_checks": len(checks),
              "checked_files": checks, "new_FE_jobs": 0}
    if mode == "results":
        run = json.loads((root / "06_验证记录/统一入口实际执行.json").read_text("utf-8"))
        assert run["passed"] and run["mode"] == "all" and run["new_FE_jobs"] == 0
        assert run["source_check"]["passed"] and run["source_check"]["checks"] == 105
        assert run["retained_preload_check"]["source_rows"] == 192
        assert run["concentration_check"]["passed"]
        assert run["concentration_check"]["native_allocation_rows"] == 72768
        report["MATLAB_execution"] = run
        report["retained_word_check"] = verify_retained_words(root)
        report["exact_CSV_comparison_scope"] = "Same MATLAB release and deterministic inputs. The included analytical checks apply their separately stated numerical tolerances."
    if cycle_dir is not None:
        cycle_dir = Path(cycle_dir).resolve()
        cycle_checks = []
        for item in manifest["cycle_csvs"]:
            reference = root / item["path"]
            reproduced = cycle_dir / reference.name
            head_a, rows_a = csv_rows(reference)
            head_b, rows_b = csv_rows(reproduced)
            assert head_a == head_b
            assert collections.Counter(map(tuple, rows_a)) == collections.Counter(map(tuple, rows_b)), reference.name
            cycle_checks.append({"file": reference.name, "rows": len(rows_a),
                                 "columns": len(head_a), "row_order_equal": rows_a == rows_b,
                                 "all_cell_strings_and_row_multiplicities_equal": True,
                                 "reproduced_sha256": sha(reproduced)})
        report["cycle_checks"] = cycle_checks
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=HERE / "numerical_assets_manifest.json")
    parser.add_argument("--mode", choices=["source", "results"], default="source")
    parser.add_argument("--cycle-dir", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text("utf-8"))
    report = verify(args.root, manifest, args.mode, args.cycle_dir)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("checked_files", "MATLAB_execution")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
