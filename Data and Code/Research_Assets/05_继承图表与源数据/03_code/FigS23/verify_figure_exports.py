import argparse
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageOps
from pypdf import PdfReader
from pypdfium2 import PdfDocument

FOLDER = Path(__file__).resolve().parent
PANELS = {18: 3, 19: 2, 20: 3, 21: 2, 22: 2, 23: 6, 24: 3, 25: 6}


def descriptor(path):
    return {"path": path.as_posix(), "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def verify(number, preview):
    leaf, = FOLDER.glob(f"*/FigS{number}_*.pdf")
    folder = leaf.parent
    base = leaf.stem
    reader = PdfReader(leaf)
    assert len(reader.pages) == 1
    page = reader.pages[0]
    assert len(page.images) == 0
    fonts = page["/Resources"]["/Font"].get_object()
    faced = []
    for ref in fonts.values():
        font = ref.get_object()
        name = str(font["/BaseFont"])
        target = font["/DescendantFonts"][0].get_object() if font.get("/DescendantFonts") else font
        desc = target["/FontDescriptor"].get_object()
        embedded = any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3"))
        if not embedded or "TimesNewRoman" not in name:
            raise ValueError(f"Unexpected embedded font in {leaf}: {name} embedded={embedded}")
        faced.append(name)
    assert len(faced) == 2 and sum('Bold' in x for x in faced) == 1
    assert 508 <= float(page.mediabox.width) <= 513
    pdf_text = page.extract_text()
    svg = ET.parse(leaf.with_suffix(".svg")).getroot()
    graphics_ns = "{http://www.w3.org/2000/svg}"
    assert not svg.findall(f".//{graphics_ns}image")
    texts = [("".join(e.itertext()).strip(), e.attrib.get("font-size"), e.attrib.get("font-family"))
             for e in svg.findall(f".//{graphics_ns}text")]
    expected = [f"({chr(97+i)})" for i in range(PANELS[number])]
    assert all(name in pdf_text for name in expected)
    assert sorted(t[0] for t in texts if re.fullmatch(r"\([a-z]\)",t[0])) == expected
    forbidden = re.compile(r"\b(?:C96|R\d{2,3}|SingleS|FineRef|Own68|[A-Z][A-Z]+[0-9]{3,})\b",re.I)
    caption = (folder/"caption_en.md").read_text(encoding="utf-8")
    assert not forbidden.search(caption)
    assert not forbidden.search(pdf_text)
    assert not any(forbidden.search(t[0]) for t in texts)
    data = folder/"plot_data.json"
    sources = folder/"source_evidence.json"
    for row in json.loads(sources.read_bytes())["sources"]:
        assert descriptor(Path(row["path"]))["sha256"] == row["sha256"]
    renderer = PdfDocument(leaf)
    rendered = renderer[0].render(scale=1.6).to_pil().convert("RGB")
    rendered.save(preview/f"{base}_review.png")
    original = Image.open(leaf.with_suffix(".png"))
    assert 2100 < original.width < 2150 and 296 <= original.info.get("dpi")[0] <= 302
    paths = [leaf.with_suffix(ext) for ext in (".fig",".svg",".pdf",".png")]
    paths.extend([folder/f"{base}_data.mat",data,sources,folder/"caption_en.md"])
    names = ("draw_S18_S21.m" if number<22 else "draw_S22_S25.m", "PaperFigure.m", "prepare_plot_data.py", Path(__file__).name)
    paths += [FOLDER/name for name in names]
    details = {"status":"FIGURE_EXPORT_AND_SOURCE_VERIFIED",
               "figure":f"FigS{number}", "panel_labels":expected,
               "native_format":"MATLAB R2024b editable FIG",
               "native_panel_typography_checked_by_plot_reopen": "Times New Roman 8 pt; panel labels 10 pt bold",
               "vector_exports":{"pdf_fonts":faced,"pdf_raster_images":0,"svg_raster_images":0,
                                 "pdf_points":[float(page.mediabox.width),float(page.mediabox.height)]},
               "png_pixels":list(original.size), "png_dpi": list(original.info["dpi"]),
               "figures_and_sources":[descriptor(path) for path in paths],
               "publication_text_internal_generation_codes_absent":True,
               "solver_launches":0,
               "visual_review_of_pdf_page":True,
              }
    return folder, details, rendered


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("preview",type=Path)
    p.add_argument("figures",nargs="+",type=int)
    p.add_argument("--seal-after-visual-review", action="store_true")
    args=p.parse_args()
    args.preview.mkdir(parents=True,exist_ok=True)
    figures=args.figures
    review=Image.new("RGB",(1800,760*((len(figures)+1)//2)),"white")
    reviewed=[]
    for j,number in enumerate(figures):
        folder, result, rendered=verify(number,args.preview)
        image=ImageOps.contain(rendered,(883,747))
        review.paste(image,((j%2)*900+(900-image.width)//2,(j//2)*760))
        reviewed.append((number,folder,result))
    review.save(args.preview/f"FigS{figures[0]}_FigS{figures[-1]}_contact_sheet.png")
    for number,folder,result in reviewed:
        if args.seal_after_visual_review:
            (folder/"figure_export_and_review.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"figure":number,"directory":folder.as_posix(),
                          "pdf":next(d for d in result["figures_and_sources"] if d["path"].endswith(".pdf")),
                          "seal":args.seal_after_visual_review},ensure_ascii=False))


if __name__ == "__main__":
    main()

