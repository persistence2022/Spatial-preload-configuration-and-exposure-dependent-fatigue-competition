import os
"""Reformat two archived plots without reopening their scientific carriers."""
import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, localcontext
from pathlib import Path
from xml.etree import ElementTree as ET

from pypdf import PdfReader
import pypdfium2 as pdfium
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


OUT = Path(__file__).resolve().parent
STAGE = OUT.parent.parent
ORIGIN = STAGE / "02_source_data" / "FigS16"
A = STAGE / "06_审查记录" / "abaqus"
STEM = "My1516_ON_NO_four_service_steps_native_clocks"
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
PAGE_W, PAGE_H = 510, 370
INK, DATA, GRID = "#27323A", "#39515D", "#DCE2E5"
DIM, FAINT = "#ABB6BD", "#C8D1D6"
DE = Decimal
UNIT = DE("0.000000001")
ODB_SOURCE = ORIGIN / "My1516_ON_NO_saved_response_component_differences.svg"
FIL_SOURCE = ORIGIN / "My1516_ON_NO_FIL_global_section_force_differences.svg"
BASIS = ORIGIN / "linked" / "31c6ea4a3d.json"


def descriptor(path, contents=None):
    b = path.read_bytes() if contents is None else contents
    return dict(path=str(path), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def exact_source(path, expected):
    assert path.is_relative_to(STAGE) and path.resolve(strict=True) == path
    assert 0 < path.stat().st_size < 2**18
    b = path.read_bytes()
    d = descriptor(path, b)
    assert (d["bytes"], d["sha256"]) == expected, d
    return d, b


def node(root, tag, **attrs):
    return ET.SubElement(root, f"{{{SVG}}}{tag}", {k: str(v) for k, v in attrs.items()})


def num(x):
    return format(DE(x).quantize(UNIT), "f")


@dataclass(frozen=True)
class Panel:
    letter: str
    basis: str
    series: str
    label: str
    letter_x: int
    label_x: int
    left: int
    right: int
    top: int
    bottom: int
    source_left: int
    source_top: int
    source_height: int
    ticks: tuple[str, ...]

    def xy(self, sx, sy):
        with localcontext() as c:
            c.prec = 50
            x = DE(self.left) + (DE(sx) - self.source_left) * (self.right - self.left) / 848
            y = DE(self.top) + (DE(sy) - self.source_top) * (self.bottom - self.top) / self.source_height
        return DE(num(x)), DE(num(y))


PANELS = (
    Panel("a", "ODB", "U", "Max |ΔU| (mm)", 12, 25, 53, 242, 27, 103,
          145, 133, 118, ("3", "2.25", "1.5", "0.75", "0")),
    Panel("b", "ODB", "S", "Max |ΔS| (MPa)", 12, 25, 53, 242, 125, 201,
          145, 291, 118, ("3", "2.25", "1.5", "0.75", "0")),
    Panel("c", "ODB", "SF", "Max |ΔSF| (N)", 12, 25, 53, 242, 223, 299,
          145, 449, 118, ("70", "52.5", "35", "17.5", "0")),
    Panel("d", "FIL", "LS1-1", "ΔF at LS1-1 (N)", 270, 282, 314, 491, 27, 151,
          113, 129, 168, ("150", "100", "50", "0")),
    Panel("e", "FIL", "LS2-1", "ΔF at LS2-1 (N)", 270, 282, 314, 491, 180, 299,
          113, 349, 168, ("4", "2", "0", "−2", "−4")),
)
CLOCK_COUNTS = {5: 46, 6: 86, 7: 86, 8: 46}
KEYS = [f"{step}/{frame}" for step, n in CLOCK_COUNTS.items() for frame in range(1, n + 1)]
ENDS = [f"{step}/{n}" for step, n in CLOCK_COUNTS.items()]


class VectorPage:
    def __init__(self, path):
        self.root = ET.Element(f"{{{SVG}}}svg", width=f"{PAGE_W}pt", height=f"{PAGE_H}pt",
                               viewBox=f"0 0 {PAGE_W} {PAGE_H}", role="img")
        node(self.root, "title").text = "ON–NO response at the native ODB and FIL clocks"
        node(self.root, "desc").text = (
            "The left and right columns use separate native clocks. "
            "Point centers and matching-endpoint symbols retain the archived display coordinates "
            "under one affine transform per panel."
        )
        node(self.root, "rect", x=0, y=0, width=PAGE_W, height=PAGE_H, fill="white")
        self.scope = self.root
        self.pdf = canvas.Canvas(str(path), pagesize=(PAGE_W, PAGE_H), invariant=1, pageCompression=1)
        self.pdf.setTitle("ON–NO response at the native ODB and FIL clocks")
        self.pdf.setLineCap(1)
        self.pdf.setLineJoin(1)

    def paragraph(self, x, y, label, *, align="start", angle=0, bold=False, color=INK):
        point = 10 if bold else 8
        attrs = {"x": x, "y": y, "fill": color, "font-family": "Times New Roman",
                 "font-size": point, "font-weight": "bold" if bold else "normal",
                 "text-anchor": align}
        if angle:
            attrs["transform"] = f"rotate({angle} {x} {y})"
        label_node = node(self.scope, "text", **attrs)
        if label.startswith("ΔF at "):
            label_node.text = "Δ"
            node(label_node, "tspan", **{"font-style":"italic"}).text = "F"
            node(label_node, "tspan").text = label[2:]
        else:
            label_node.text = label
        p = self.pdf
        p.saveState()
        p.translate(float(x), PAGE_H - float(y))
        p.rotate(-angle)
        p.setFillColor(HexColor(color))
        p.setFont("TNR-Bold" if bold else "TNR", point)
        if label.startswith("ΔF at "):
            parts = [("Δ", "TNR"), ("F", "TNR-Italic"), (label[2:], "TNR")]
            widths = [pdfmetrics.stringWidth(v, f, point) for v, f in parts]
            cursor = -{"start":0, "middle":.5, "end":1}[align] * sum(widths)
            for (v, f), width in zip(parts, widths):
                p.setFont(f, point)
                p.drawString(cursor, 0, v)
                cursor += width
        else:
            {"start": p.drawString, "middle": p.drawCentredString, "end": p.drawRightString}[align](0, 0, label)
        p.restoreState()

    def line(self, x1, y1, x2, y2, *, color=INK, width=.45, dash=False):
        style = {"stroke": color, "stroke-width": width}
        if dash:
            style["stroke-dasharray"] = "2.2 2.2"
        node(self.scope, "line", x1=x1, y1=y1, x2=x2, y2=y2, **style)
        p = self.pdf
        p.saveState()
        p.setStrokeColor(HexColor(color))
        p.setLineWidth(width)
        if dash:
            p.setDash([2.2, 2.2])
        p.line(float(x1), PAGE_H - float(y1), float(x2), PAGE_H - float(y2))
        p.restoreState()

    def marker(self, x, y, shape="dot", *, annotation=False, **identity):
        x, y = DE(str(x)), DE(str(y))
        p = self.pdf
        p.saveState()
        p.setFillColor(HexColor(DATA))
        p.setStrokeColor(HexColor(DATA))
        p.setLineWidth(.65 if annotation else .51)
        if shape in ("dot", "ring"):
            radius = DE("2.25") if shape == "ring" else DE(".75")
            style = {"fill": "none", "stroke": DATA,
                     "stroke-width": ".65" if annotation else ".51"} if shape == "ring" else {"fill": DATA}
            node(self.scope, "circle", cx=num(x), cy=num(y), r=radius, **style, **identity)
            p.circle(float(x), PAGE_H - float(y), float(radius), stroke=shape == "ring", fill=shape == "dot")
        elif shape == "square":
            side = DE("1.45")
            node(self.scope, "rect", x=num(x-side/2), y=num(y-side/2),
                 width=side, height=side, fill=DATA, **identity)
            p.rect(float(x-side/2), PAGE_H-float(y+side/2), float(side), float(side), stroke=0, fill=1)
        elif shape == "triangle":
            corners = ((x, y-DE("1.15")), (x+DE(".95"), y+DE(".575")),
                       (x-DE(".95"), y+DE(".575")))
            xy = " ".join(f"{num(a)},{num(b)}" for a, b in corners)
            node(self.scope, "polygon", points=xy, fill="none", stroke=DATA,
                 **{"stroke-width": ".51"}, **identity)
            path = p.beginPath()
            a, b = corners[0]
            path.moveTo(float(a), PAGE_H - float(b))
            for a, b in corners[1:]:
                path.lineTo(float(a), PAGE_H - float(b))
            path.close()
            p.drawPath(path, stroke=1, fill=0)
        else:
            raise ValueError(shape)
        p.restoreState()

    def axes(self, panel):
        p = panel
        self.paragraph(p.letter_x, p.top-5, f"({p.letter})", bold=True)
        self.paragraph(p.label_x, (p.top+p.bottom)/2, p.label, align="middle", angle=-90)
        for i, value in enumerate(p.ticks):
            y = p.top + i*(p.bottom-p.top)/(len(p.ticks)-1)
            strong = value == "0"
            self.line(p.left, y, p.right, y, color=DIM if strong else GRID, width=.40)
            self.line(p.left-2.7, y, p.left, y, width=.45)
            self.paragraph(p.left-5, y+2.7, value, align="end")
        for i in range(5):
            x = p.left + i*(p.right-p.left)/4
            if i > 0:
                self.line(x, p.top, x, p.bottom, color=FAINT, width=.40, dash=True)
            self.line(x, p.bottom, x, p.bottom+2.7, width=.45)
        self.line(p.left, p.top, p.left, p.bottom, width=.55)
        self.line(p.left, p.bottom, p.right, p.bottom, width=.55)

    def step_axis(self, panel):
        for k in range(4):
            x = panel.left + (k+.5)*(panel.right-panel.left)/4
            self.paragraph(x, panel.bottom+13.4, f"Step {k+5}", align="middle")
        self.paragraph((panel.left+panel.right)/2, panel.bottom+29,
                       f"Service step and {panel.basis} step time", align="middle")

    def finish(self, path):
        self.pdf.showPage()
        self.pdf.save()
        ET.indent(self.root, space="  ")
        ET.ElementTree(self.root).write(path, encoding="utf-8", xml_declaration=True)


def read_points(odb_xml, fil_xml):
    primary = {}
    rings = {}
    for e in odb_xml:
        if "data-key" in e.attrib:
            key = ("ODB", e.attrib["data-field"], "", e.attrib["data-key"])
            assert key not in primary
            primary[key] = e
            previous = key
        elif "data-qualified-endpoint" in e.attrib:
            assert e.attrib["data-qualified-endpoint"] == previous[-1]
            assert previous not in rings and e.attrib["cx"] == primary[previous].attrib["cx"]
            assert e.attrib["cy"] == primary[previous].attrib["cy"]
            rings[previous] = e
    peaks = []
    for e in fil_xml:
        if "data-key" in e.attrib:
            key = ("FIL", e.attrib["data-beam"], e.attrib["data-axis"], e.attrib["data-key"])
            assert key not in primary
            primary[key] = e
        elif "data-peak" in e.attrib:
            peaks.append(e)
    assert set(primary) == (
        {("ODB", field, "", key) for field in ("U", "S", "SF") for key in KEYS}
        | {("FIL", beam, axis, key) for beam in ("LS1-1", "LS2-1") for axis in "XYZ" for key in KEYS})
    assert set(rings) == {("ODB", field, "", key) for field in ("U", "S", "SF") for key in ENDS}
    assert len(peaks) == 1 and peaks[0].attrib["data-peak"] == "LS1-1/Y/6/86"
    return primary, rings, {("FIL", "LS1-1", "Y", "6/86"): peaks[0]}


def drawn_mark(page, panel, key, e, kind):
    basis, channel, axis, state = key
    sx, sy = e.attrib["cx"], e.attrib["cy"]
    x, y = panel.xy(sx, sy)
    style = "ring" if kind != "point" else {"": "dot", "X": "dot", "Y": "square", "Z": "triangle"}[axis]
    tagged = {"data-clock": basis, "data-series": channel, "data-axis": axis, "data-key": state,
              "data-mark-kind": kind, "data-source-cx": sx, "data-source-cy": sy}
    page.marker(x, y, style, annotation=kind!="point", **tagged)


def center(e):
    if e.tag.endswith("}circle"):
        return DE(e.attrib["cx"]), DE(e.attrib["cy"])
    if e.tag.endswith("}rect"):
        return (DE(e.attrib["x"]) + DE(e.attrib["width"])/2,
                DE(e.attrib["y"]) + DE(e.attrib["height"])/2)
    assert e.tag.endswith("}polygon")
    pairs = [[DE(s) for s in p.split(",")] for p in e.attrib["points"].split()]
    return tuple(sum(pair[j] for pair in pairs)/3 for j in range(2))


def audit_svg(path, primary, rings, peaks):
    checked = set()
    kind_to_source = {"point": primary, "qualified-endpoint": rings, "fil-peak": peaks}
    transforms = {(p.basis, p.series): p for p in PANELS}
    root = ET.parse(path).getroot()
    for e in root.iter():
        if "data-mark-kind" not in e.attrib:
            continue
        d = e.attrib
        key = tuple(d["data-"+s] for s in ("clock", "series", "axis", "key"))
        kind = d["data-mark-kind"]
        assert (kind, key) not in checked
        checked.add((kind, key))
        old = kind_to_source[kind][key].attrib
        assert d["data-source-cx"] == old["cx"] and d["data-source-cy"] == old["cy"]
        x, y = transforms[key[:2]].xy(old["cx"], old["cy"])
        assert center(e) == (x,y), (kind,key)
    assert checked == {(kind,k) for kind, source in kind_to_source.items() for k in source}
    for e in root.iter():
        if e.tag.endswith("}text"):
            is_panel = e.text in {f"({p.letter})" for p in PANELS}
            assert e.attrib["font-family"] == "Times New Roman"
            assert e.attrib["font-size"] == ("10" if is_panel else "8")
            assert e.attrib["font-weight"] == ("bold" if is_panel else "normal")
    return Counter(kind for kind, key in checked)


def lower_bound_provenance():
                                                                                       
    payload_root = STAGE / "02_source_data" / "FigS16" / "quantitative_sources"
    fields = [('My1516_fresh_full_pair_own_load_and_response_independently_verified.json', 670105, 'c3ae2e87ddfda361f7b36cfe4cac3637f3f7f9a9cb0e8a863b36ab0242a90e7a', '758b3c880353cba488ad7d96d4f578de17970251534e04720166962a30a6afc1'), ('My1516_ON_NO_own_FIL_section_vectors_in_global_axes_verified.json', 2760325, '8da67ce428c6fe038b931d6c4378895549a23f6426591db7ea08fdd8718eeace', 'b80b39fbfc06a1125c479756667e4d62cef8fcf2e83f230b2893fea920f30c27')]
    links = []
    for name, n, payload_sha, original_sha in fields:
        path = payload_root / name
        access = Path("\\\\?\\" + str(path.absolute()))
        raw = access.read_bytes()
        assert len(raw) == n and hashlib.sha256(raw).hexdigest() == payload_sha
        scientific = json.loads(raw)
        count = len(scientific["rows"]) if "rows" in scientific else len(scientific["paired_sections_original_and_derived"])
        assert count == (264 if "rows" in scientific else 528)
        links.append(dict(path=str(path), bytes=n,
                          packaged_payload_sha256=payload_sha,
                          recorded_sha256=original_sha, body_read=True,
                          scientific_records=count))
    return links


def main():
    pdf, svg, png = [OUT/f"{STEM}.{ext}" for ext in ("pdf", "svg", "png")]
    proof = OUT / "figure_export_and_review.json"
    assert all(not p.exists() for p in (pdf, svg, png, proof)), "Use an unclaimed export directory"
    odb, b1 = exact_source(ODB_SOURCE, (95257, "4846f06fac578c1c55c1ed9f4969850437a261142a7a3fff26b2939b719d0d06"))
    fil, b2 = exact_source(FIL_SOURCE, (207997, "ca241e78d26fb3665f6eb79b6ef1c6f6c6108966ad1436740fd60be37b986895"))
    basis, b3 = exact_source(BASIS, (969, "92ddfa28435fd93d02a45eeae868fc36b8c47f243035d6b04d7c72e265da88f4"))
    q = json.loads(b3)
    assert q["figure"]["sha256"] == odb["sha256"]
    assert q["engineering_reference_accepted"] is False
    known_links = lower_bound_provenance()
    assert q["source_pair_sha256"] == known_links[0]["recorded_sha256"]
    primary, rings, peaks = read_points(ET.fromstring(b1), ET.fromstring(b2))
    windows_fonts = Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"
    for name, leaf in (("TNR", "times.ttf"), ("TNR-Bold", "timesbd.ttf"), ("TNR-Italic", "timesi.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(windows_fonts / leaf)))
    page = VectorPage(pdf)
    for p in PANELS:
        page.scope = node(page.root, "g", **{"data-panel": p.letter, "data-independent-clock": p.basis})
        page.axes(p)
        for key, e in primary.items():
            if key[:2] == (p.basis,p.series):
                drawn_mark(page,p,key,e,"point")
        for mapping, kind in ((rings,"qualified-endpoint"), (peaks,"fil-peak")):
            for key, e in mapping.items():
                if key[:2] == (p.basis,p.series):
                    drawn_mark(page,p,key,e,kind)
        if p.letter in "ce":
            page.step_axis(p)

    page.scope = page.root
    page.line(257,13,257,334,color=GRID,width=.5)
    page.marker(60,347,"ring", annotation=True)
    page.paragraph(66,349.5,"FIL–ODB clock agreement at load-matched endpoints")
    for x, shape, label in ((330, "dot", "Global X"), (384, "square", "Global Y"),
                            (438, "triangle", "Global Z")):
        page.marker(x,347,shape)
        page.paragraph(x+5,349.5,label)
    page.finish(svg)

    counts = audit_svg(svg, primary, rings, peaks)
    reader = PdfReader(pdf)
    assert len(reader.pages)==1
    pg = reader.pages[0]
    assert (float(pg.mediabox.width),float(pg.mediabox.height)) == (PAGE_W,PAGE_H)
    assert len(pg.images) == 0
    fonts = {}
    for f in pg["/Resources"]["/Font"].get_object().values():
        f = f.get_object()
        name = str(f["/BaseFont"]).split("+")[-1]
        if "TimesNewRoman" in name:
            fonts[name] = len(f["/FontDescriptor"].get_object()["/FontFile2"].get_object().get_data())
    assert set(fonts) == {"TimesNewRomanPSMT","TimesNewRomanPS-BoldMT"}
    assert all(f for f in fonts.values())
    assert all(f"({p.letter})" in pg.extract_text() for p in PANELS)
    with pdfium.PdfDocument(str(pdf)) as src:
        out = src[0].render(scale=300/72).to_pil()
        out.save(png, dpi=(300, 300))
        pixels = out.size

    summary = {
        "source_mode": "Editable SVG source coordinate re-layout; directly authored vector PDF",
        "sources": {"ODB_published_vector": odb, "FIL_published_vector": fil,
                    "compact_ODB_basis_record": basis, "prior_full_evidence_links_lstat_only": known_links},
        "native_plot_points_exactly_one_to_one": dict(counts),
        "original_display_precision_only": True,
        "point_check": "Exact original per-mark identifier and stored coordinates plus equality of actual drawn center to the certified affine transform.",
        "service_step_original_positive_key_counts_per_series": CLOCK_COUNTS,
        "independent_clock_assignments": {"a–c":"ODB", "d–e":"FIL"},
        "matching_positive_cross_format_endpoints": ENDS,
        "independent_FULL_PATH_clock_mapping_relaxed": False,
        "engineering_reference_accepted":False,
        "no_solver_scientific_archive_or_native_FE_access":True,
        "no_native_MATLAB_source_claim":True,
        "figure_font":{"family":"Times New Roman","points":8,"lowercase_panel_labels_points":10,"panel_labels_bold":True},
        "PDF":{"size_points":[PAGE_W,PAGE_H],"embedded_true_type_font_bytes":fonts,"raster_image_objects":0},
        "PNG":{"width_height_pixels":pixels,"dpi":300},
        "artifacts": [descriptor(v) for v in (svg,pdf,png,Path(__file__).resolve(),OUT/"caption_en.md")],
    }
    with proof.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(summary,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print(json.dumps(descriptor(proof),ensure_ascii=False))


if __name__ == "__main__":
    main()

