"""Export registered MATLAB figures as vector PDFs with embedded fonts.

Run after the numerical/native graphics exporters. No FE solver is invoked.
Requires MATLAB R2024b and PyMuPDF. PowerPoint/SVG compositions are not replaced.
"""
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, tempfile
import pymupdf


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def finalize_pdf(path, width, height):
    path = Path(path)
    doc = pymupdf.open(path)
    assert len(doc) == 1
    page = doc[0]
    actual = [page.rect.width * 25.4 / 72, page.rect.height * 25.4 / 72]
    assert max(abs(actual[0] - width), abs(actual[1] - height)) < 0.35
    page.set_mediabox(pymupdf.Rect(0, 0, width * 72 / 25.4, height * 72 / 25.4))
                                                                             
    content = doc.tobytes(garbage=4, deflate=False)
    doc.close()
    path.write_bytes(content)
    check = pymupdf.open(path)
    assert not check[0].get_images(full=True)
    fonts = check[0].get_fonts(full=True)
    assert fonts and all(f[1] not in ('', 'n/a') for f in fonts)
    assert all('TimesNewRoman' in f[3] or 'mwb_' in f[3] for f in fonts)
    return {'sha256': sha(path), 'width_mm': width, 'height_mm': height,
            'vector_pdf': True, 'fonts': [f[3] for f in fonts]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--matlab', default='matlab')
    parser.add_argument('--figures', nargs='*', help='Exact registered labels, for example "Figure 2"')
    parser.add_argument('--receipt', type=Path, help='Optional execution record outside the publication files')
    args = parser.parse_args()
    root = args.root.resolve()
    records = json.loads((root / 'Figure_Register.json').read_text(encoding='utf-8'))['figures']
    records = [r for r in records if r['native_source_type'] == 'MATLAB FIG'
               and (not args.figures or r['formal_label'] in args.figures)]
    if args.figures:
        assert {r['formal_label'] for r in records} == set(args.figures)
    assert records
    with tempfile.TemporaryDirectory(prefix='figure_pdf_') as temp:
        temp = Path(temp)
        jobs = []
        for number, r in enumerate(records):
            source = next(x['path'] for x in r['source_files'] if x['format'] == 'fig')
            jobs.append({'label': r['formal_label'], 'source': str(root / source),
                         'output': str(temp / f'figure_{number:02d}'), 'expected_changes': 0})
        jobs_file, receipt = temp / 'jobs.json', temp / 'actual.json'
        jobs_file.write_text(json.dumps(jobs, ensure_ascii=False), encoding='utf-8')
        code_dir = Path(__file__).resolve().parent.as_posix().replace("'", "''")
        expr = "addpath('%s'); export_registered_figure_pdfs('%s','%s');" % (
            code_dir, jobs_file.as_posix().replace("'", "''"), receipt.as_posix().replace("'", "''"))
        subprocess.run([args.matlab, '-batch', expr], check=True)
        actual = json.loads(receipt.read_text(encoding='utf-8'))
        if isinstance(actual, dict):
            actual = [actual]
        output_records = []
        for r, a in zip(records, actual):
            assert r['formal_label'] == a['label'] and a['numeric_channels_unchanged']
            raw = Path(a['output'] + '.pdf')
            proof = finalize_pdf(raw, *a['canvas_mm'])
            for entry in r['source_files'] + r['artwork_files']:
                if entry['format'] == 'pdf':
                    destination = root / entry['path']
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(raw, destination)
                    assert sha(destination) == proof['sha256']
            output_records.append({'label': r['formal_label'], **proof,
                                   'unchanged_numeric_channels': a['numeric_channel_count']})
        if args.receipt:
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            args.receipt.write_text(json.dumps(output_records, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'Exported {len(output_records)} registered vector PDFs with embedded fonts.')


if __name__ == '__main__':
    main()
