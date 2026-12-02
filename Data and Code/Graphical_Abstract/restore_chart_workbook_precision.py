"""Restore the supplied chart data to the embedded workbook without Office saving.

Only numeric <v> text in the native chart's worksheet is changed.  Native chart
caches and every other PPTX member remain byte-identical.  A source copy and a
machine-readable receipt are saved outside the publication directory.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import struct
import tempfile
import zipfile
import xml.etree.ElementTree as ET

NS = {
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pack_like(original: bytes, replacement: dict[str, bytes]) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(original)) as src:
        with zipfile.ZipFile(output, "w") as dst:
            dst.comment = src.comment
            for info in src.infolist():
                dst.writestr(info, replacement.get(info.filename, src.read(info)))
    return output.getvalue()


def members(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {name: z.read(name) for name in z.namelist()}


def rel_target(part: str, rels: ET.Element, rel_id: str) -> str:
    matches = [r for r in rels if r.attrib.get("Id") == rel_id]
    if len(matches) != 1 or matches[0].attrib.get("TargetMode") == "External":
        raise ValueError("A unique, internal package relationship is required")
    target = posixpath.normpath(posixpath.join(posixpath.dirname(part), matches[0].attrib["Target"]))
    if target.startswith("../") or target.startswith("/"):
        raise ValueError("Package relationship escapes the archive")
    return target


def cells_from_formula(formula: str) -> tuple[str, list[str]]:
    match = re.fullmatch(r"(?:'([^']+)'|([^!]+))!\$([A-Z]+)\$(\d+):\$([A-Z]+)\$(\d+)", formula)
    if not match:
        raise ValueError(f"Unsupported cell range: {formula}")
    sheet = match[1] or match[2]
    if match[3] != match[5]:
        raise ValueError("A single-column chart series is required")
    start, stop = int(match[4]), int(match[6])
    if stop < start:
        raise ValueError("Reversed chart range")
    return sheet, [f"{match[3]}{row}" for row in range(start, stop + 1)]


def bitdistance(a: float, b: float) -> int:
    if a <= 0 or b <= 0 or not (math.isfinite(a) and math.isfinite(b)):
        raise ValueError("These chart values must be finite and positive")
    return abs(struct.unpack(">Q", struct.pack(">d", a))[0] - struct.unpack(">Q", struct.pack(">d", b))[0])


def restore(pptx: Path, csv_path: Path, receipt_path: Path, dry_run: bool) -> dict:
    before = pptx.read_bytes()
    original_parts = members(before)
    csv_bytes = csv_path.read_bytes()
    rows = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig"))))
    if len(rows) != 12:
        raise ValueError("Expected exactly twelve assessment records")
    grouped = {name: [r for r in rows if r["resistance"] == name] for name in ("EC3", "F1", "W3")}
    if any(len(rs) != 4 for rs in grouped.values()):
        raise ValueError("Expected four records for each of EC3, F1 and W3")
    charts = [p for p in original_parts if re.fullmatch(r"ppt/charts/chart\d+\.xml", p)]
    if len(charts) != 1:
        raise ValueError("Expected one native chart")
    chart_part = charts[0]
    chart = ET.fromstring(original_parts[chart_part])
    external = chart.find(".//c:externalData", NS)
    if external is None:
        raise ValueError("The chart has no embedded-workbook relationship")
    rid = external.attrib[f"{{{NS['r']}}}id"]
    rel_part = str(PurePosixPath(chart_part).parent / "_rels" / (PurePosixPath(chart_part).name + ".rels"))
    workbook_part = rel_target(chart_part, ET.fromstring(original_parts[rel_part]), rid)
    workbook_before = original_parts[workbook_part]
    workbook_parts = members(workbook_before)
    workbook = ET.fromstring(workbook_parts["xl/workbook.xml"])
    workbook_rels = ET.fromstring(workbook_parts["xl/_rels/workbook.xml.rels"])
    sheet_parts = {}
    for sheet in workbook.findall("s:sheets/s:sheet", NS):
        sheet_parts[sheet.attrib["name"]] = rel_target("xl/workbook.xml", workbook_rels, sheet.attrib[f"{{{NS['r']}}}id"])

    updates: dict[str, dict[str, str]] = {}
    checks = []
    references = []
    seen = []
    series = chart.findall(".//c:ser", NS)
    if len(series) != 4:
        raise ValueError("Expected three data series and one reference series")
    for ser in series:
        label_node = ser.find("c:tx/c:strRef/c:strCache/c:pt/c:v", NS)
        if label_node is None:
            label_node = ser.find("c:tx/c:v", NS)
        if label_node is None:
            raise ValueError("Series label cache is absent")
        label = label_node.text
        seen.append(label)
        for axis, field in (("x", "delta_C"), ("y", "Gnode")):
            ref = ser.find(f"c:{axis}Val/c:numRef", NS)
            if ref is None:
                raise ValueError("A workbook-backed numeric series is required")
            sheet_name, cells = cells_from_formula(ref.find("c:f", NS).text)
            points = ref.findall("c:numCache/c:pt", NS)
            points = sorted(points, key=lambda p: int(p.attrib["idx"]))
            if [int(p.attrib["idx"]) for p in points] != list(range(len(cells))):
                raise ValueError("Chart cache indices are incomplete")
            cache = [p.find("c:v", NS).text for p in points]
            part = sheet_parts[sheet_name]
            sheet_xml = ET.fromstring(workbook_parts[part])
            values = {c.attrib["r"]: c.find("s:v", NS).text for c in sheet_xml.findall(".//s:c", NS) if c.find("s:v", NS) is not None}
            if label in grouped:
                expected = [r[field] for r in grouped[label]]
                if cache != expected or len(cells) != 4:
                    raise ValueError(f"{label} {axis} cache is not the exact supplied source")
                for cell, source in zip(cells, expected):
                    old = values[cell]
                    delta = bitdistance(float(source), float(old))
                    if delta > 4:
                        raise ValueError(f"{sheet_name}!{cell} differs by {delta} ULP, beyond the diagnosed serialization change")
                    updates.setdefault(part, {})[cell] = source
                    checks.append({"series": label, "axis": axis, "sheet": sheet_name, "cell": cell,
                                   "source": source, "before_workbook": old, "before_hex": float(old).hex(),
                                   "after_hex": float(source).hex(), "ulp_before": delta,
                                   "text_changed": old != source, "numeric_changed": float(old) != float(source)})
            else:
                if label != "Unchanged joint damage":
                    raise ValueError(f"Unexpected series: {label}")
                expected = [0.6, 0.95] if axis == "x" else [1.0, 1.0]
                if len(cells) != 2 or [float(v) for v in cache] != expected or [float(values[c]) for c in cells] != expected:
                    raise ValueError("Reference-point coordinates changed")
                references.append({"axis": axis, "cells": cells, "cache": cache, "workbook": [values[c] for c in cells], "expected": expected})
    if set(seen) != {"EC3", "F1", "W3", "Unchanged joint damage"} or len(checks) != 24:
        raise ValueError("Incomplete assessment-series coverage")

    changed_sheets = {}
    for part, cell_values in updates.items():
        text = workbook_parts[part].decode("utf-8")
        for cell, value in cell_values.items():
            pattern = re.compile(r'(<(?:\w+:)?c\b[^>]*\br="' + re.escape(cell) + r'"[^>]*>.*?<(?:\w+:)?v>)([^<]*)(</(?:\w+:)?v>.*?</(?:\w+:)?c>)', re.S)
            text, count = pattern.subn(lambda m: m[1] + value + m[3], text)
            if count != 1:
                raise ValueError(f"Expected one exact cell {cell}, got {count}")
        changed_sheets[part] = text.encode("utf-8")
    workbook_after = pack_like(workbook_before, changed_sheets)
    after = pack_like(before, {workbook_part: workbook_after})
    after_parts = members(after)
    wb_after_parts = members(workbook_after)
    if set(original_parts) != set(after_parts) or set(workbook_parts) != set(wb_after_parts):
        raise AssertionError("Archive member set changed")
    ppt_diffs = [k for k in original_parts if original_parts[k] != after_parts[k]]
    xlsx_diffs = [k for k in workbook_parts if workbook_parts[k] != wb_after_parts[k]]
    if any(k != workbook_part for k in ppt_diffs) or any(k not in updates for k in xlsx_diffs):
        raise AssertionError("Unexpected package part changed")
    for part, cell_values in updates.items():
        parsed = ET.fromstring(wb_after_parts[part])
        actual = {c.attrib["r"]: c.find("s:v", NS).text for c in parsed.findall(".//s:c", NS) if c.find("s:v", NS) is not None}
        if any(actual[cell] != value for cell, value in cell_values.items()):
            raise AssertionError("Repacked workbook did not preserve exact source text")

    record = {"operation": "Restore exact source decimal words in native chart workbook",
              "dry_run": dry_run, "pptx": str(pptx.resolve()), "csv": str(csv_path.resolve()),
              "source_csv_sha256": sha(csv_bytes), "before_pptx_sha256": sha(before),
              "after_pptx_sha256": sha(after), "source_data_unchanged": True,
              "workbook_part": workbook_part, "changed_pptx_parts": ppt_diffs,
              "changed_xlsx_parts": xlsx_diffs, "chart_cache_sha256_before": sha(original_parts[chart_part]),
              "chart_cache_sha256_after": sha(after_parts[chart_part]),
              "all_other_pptx_parts_byte_identical": True, "all_other_xlsx_parts_byte_identical": True,
              "data_coordinate_count": len(checks), "reference_point_count": 2,
              "text_changes": sum(c["text_changed"] for c in checks),
              "binary64_changes": sum(c["numeric_changed"] for c in checks),
              "checks": checks, "reference_checks": references,
              "all_source_cache_workbook_words_equal_after": True}
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    if not dry_run:
        archive_dir = receipt_path.parent / "Graphical_Abstract_workbook_precision_originals"
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive = archive_dir / f"{pptx.stem}_{sha(before)[:16]}.pptx"
        if archive.exists() and archive.read_bytes() != before:
            raise FileExistsError("An inconsistent source archive already exists")
        if not archive.exists():
            archive.write_bytes(before)
        record["original_archive"] = str(archive.resolve())
        record["original_archive_sha256"] = sha(archive.read_bytes())
                                                                               
        if pptx.read_bytes() != before:
            raise RuntimeError("PowerPoint source changed during verification")
        fd, temp_name = tempfile.mkstemp(prefix=pptx.stem + "_precision_", suffix=".pptx", dir=pptx.parent)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(after)
            if sha(Path(temp_name).read_bytes()) != sha(after):
                raise AssertionError("Temporary file hash mismatch")
            os.replace(temp_name, pptx)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        record["actual_final_sha256"] = sha(pptx.read_bytes())
    receipt_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pptx", required=True, type=Path)
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    result = restore(args.pptx, args.csv, args.receipt, args.dry_run)
    print(json.dumps({k: result[k] for k in ["dry_run", "data_coordinate_count", "text_changes", "binary64_changes", "all_source_cache_workbook_words_equal_after", "before_pptx_sha256", "after_pptx_sha256"]}, indent=2))
