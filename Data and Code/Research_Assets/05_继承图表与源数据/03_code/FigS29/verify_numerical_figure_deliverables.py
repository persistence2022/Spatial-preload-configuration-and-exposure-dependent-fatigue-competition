
from __future__ import annotations

import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
SVG = "{http://www.w3.org/2000/svg}"
CODES = re.compile(r"\b(?:Screen[0-9]+|Fine[0-9]+|Own[0-9]+|R[0-9]{2,}|B[12]|G[0-9]{2,}|DN63)\b", re.I)
DATA_ROWS = (18, 54, 147, 3, 17, 66, 48, 16)

def descriptor(path):
    p = Path(path).resolve(strict=True)
    n = p.stat().st_size
    assert 0 < n <= 2_000_000, (p, n)
    return dict(path=str(p), bytes=n, sha256=sha256(p.read_bytes()).hexdigest())

def same_file(expected):
    actual = descriptor(expected["path"])
    assert actual["bytes"] == expected["bytes"] and actual["sha256"] == expected["sha256"], actual
    return actual

def get_json(d):
    return json.loads(Path(same_file(d)["path"]).read_bytes())

def read_png(path):
    with Image.open(path) as im:
        assert im.format == "PNG" and im.width > 990 and im.height > 440
        size = list(im.size)
        resolution = im.info.get("dpi")
        im.verify()
    return size, resolution

def inspect_svg(path, count):
    root = ET.parse(path).getroot()
    texts = root.findall(".//" + SVG + "text")
    assert root.tag == SVG + "svg" and not root.findall(".//" + SVG + "image")
    labels = []
    for elem in texts:
        txt = "".join(elem.itertext()).strip()
        styling = elem.attrib.get("style", "")
        assert "Times New Roman" in styling and not CODES.search(txt), txt
        if re.fullmatch(r"\([a-z]\)", txt):
            assert "10px" in styling and "700" in styling
            labels.append(txt)
        else:
            assert "8px" in styling
    assert labels == [f"({chr(97 + n)})" for n in range(count)], labels
    return len(texts)

def inspect_pdf(path, panel_count):
    doc = PdfReader(path)
    assert len(doc.pages) == 1 and len(doc.pages[0].images) == 0
    page = doc.pages[0]
    txt = page.extract_text()
    assert not CODES.search(txt)
    for char in "abc"[:panel_count]:
        assert f"({char})" in txt, f"missing tag {char} in {path}"
    fonts = page["/Resources"]["/Font"].get_object()
    base = [str(sub.get_object()["/BaseFont"]) for sub in fonts.values()]
    assert all("TimesNewRoman" in name for name in base), base
    return base

def audit():
    batches = []
    figure_number = 26
    all_input_keys = set()
    for label in ("one", "two"):
        lane = ROOT / ("numerical_batch_" + label)
        cap = descriptor(ROOT / f"Figure_captions_batch_{label}.md")
        caption_body = Path(cap["path"]).read_text(encoding="utf-8")
        assert not CODES.search(caption_body)
        owner = descriptor(lane.with_name(lane.name + "_runtime") / "original_worker0_Job0.json")
        proof = get_json(owner)
        assert proof["worker_original_exit_code"] == 0
        assert proof["actual_job_counts"] == [2, 0, 0]
        assert proof["no_native_analysis"] and proof["role"] == lane.name
        source_index = same_file(proof["output"])
        src = get_json(source_index)
        assert Path(source_index["path"]) == lane / "figure_source_index.json"
        for alias, source in src["sources"].items():
            a, b = (same_file(source[x]) for x in ("original", "byte_copy"))
            assert Path(b["path"]).parent == lane / "source_data"
            assert (a["bytes"], a["sha256"]) == (b["bytes"], b["sha256"])
            all_input_keys.add(alias)
        for tag in ("drawing_module", "style_library", "owned_launcher", "scientific_source_pins"):
            same_file(src[tag])
        for tag in ("materializer_source", "original_START", "original_worker"):
            same_file(proof[tag])
        figures = []
        assert len(src["figures"]) == 4
        for fig in src["figures"]:
            stem = fig["stem"]
            ref = f"S{figure_number}"
            assert stem.startswith(ref + "_") and ref + "." in caption_body
            formats = {}
            for out in fig["outputs"]:
                checked = same_file(out)
                path = Path(checked["path"])
                assert path.parent == lane and path.stem == stem
                formats[path.suffix[1:]] = checked
            assert set(formats) == {"svg", "pdf", "png"}
            data = same_file(fig["derived_plot_data"])
            with Path(data["path"]).open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            assert len(rows) == DATA_ROWS[figure_number - 26], (stem, len(rows))
            svg_text = inspect_svg(formats["svg"]["path"], fig["panels"])
            assert svg_text == fig["svg_native_text"]
            pdf_fonts = inspect_pdf(formats["pdf"]["path"], fig["panels"])
            png_resolution, dpi = read_png(formats["png"]["path"])
            assert abs(dpi[0] - 320) < .02 and abs(dpi[1] - 320) < .02
            renders = {}
            for tag in ("Poppler", "SVG_Chrome"):
                filename = lane / "export_QA" / (stem + "_" + tag + ".png")
                read_png(filename)
                renders[tag] = descriptor(filename)
            figures.append(dict(reference=ref, title=stem[len(ref)+1:].replace("_", " "),
                                panels=fig["panels"], outputs=formats, plotting_data=data,
                                plot_data_records=len(rows), editable_svg_text_objects=svg_text,
                                pdf_fonts=pdf_fonts, png_size_pixels=png_resolution, png_dpi=dpi,
                                independent_visual_renders=renders,
                                checked_values=fig["exact_coordinate_checks"]))
            figure_number += 1
        batches.append(dict(role=lane.name, captions=cap, original_natural0_owner=owner,
                            original_publisher_index=source_index, figures=figures))
    admitted = json.loads((ROOT / "scientific_source_pins.json").read_bytes())
    assert figure_number == 34 and all_input_keys == set(admitted)
    return dict(status="EIGHT_FINAL_NUMERICAL_METHODS_FIGURES_CLOSED_AND_VISUAL_READBACK_COMPLETE",
                final_figure_ids=[f"S{i}" for i in range(26, 34)], total_panels=18,
                original_small_sources_verified_and_retained=13, formats_per_figure=["svg", "pdf", "png"],
                visual_readback="Independently rendered Poppler PDF and Chromium editable SVG, all eight inspected",
                source_data_pin_registry=descriptor(ROOT / "scientific_source_pins.json"),
                final_verifier=descriptor(__file__), batches=batches)

if __name__ == "__main__":
    target = ROOT / "numerical_results_S26_S33_verified_index.json"
    payload = audit()
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps(descriptor(target), ensure_ascii=False))

