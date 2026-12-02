"""Rebuild the editable graphical abstract through Microsoft PowerPoint."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,shutil
from PIL import Image

def run(*args):
    subprocess.run(list(map(str,args)),check=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--package-root',type=Path,required=True)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--powershell',default=shutil.which('pwsh'),help='PowerShell 7 executable')
    args=ap.parse_args()
    source=args.package_root.resolve();out=args.output_dir.resolve();here=Path(__file__).resolve().parent
    if os.name!='nt':raise RuntimeError('Microsoft PowerPoint on Windows is required')
    if not args.powershell:raise RuntimeError('PowerShell 7 is required. Supply --powershell with its executable path')
    if out==source or source in out.parents:raise ValueError('Choose an output directory outside the article package')
    if out.exists():raise FileExistsError('Choose a new output directory')
    out.mkdir(parents=True);work=out/'working';work.mkdir()
    if not (source/'Figures/Main/Figure01.pptx').is_file():raise FileNotFoundError('The native Figure 1 source is required')
    run(sys.executable,here/'prepare_graphical_abstract.py','--package-root',source,'--work-directory',work)
    run(args.powershell,'-NoProfile','-ExecutionPolicy','Bypass','-File',here/'draw_graphical_abstract.ps1','-PackageRoot',source,'-WorkDirectory',work,'-OutputDirectory',out)
    run(sys.executable,here/'restore_chart_workbook_precision.py','--pptx',out/'Graphical_Abstract.pptx','--csv',here/'spatial_comparison.csv','--receipt',work/'chart_precision.json')
    run(sys.executable,here/'normalize_graphical_abstract_fonts.py','--pptx',out/'Graphical_Abstract.pptx','--receipt',work/'font_metadata.json')
    run(args.powershell,'-NoProfile','-ExecutionPolicy','Bypass','-File',here/'export_graphical_abstract.ps1','-Source',out/'Graphical_Abstract.pptx','-OutputDirectory',out,'-WorkDirectory',work)
    image_path=out/'Graphical_Abstract.png'
    with Image.open(image_path) as im:
        assert im.size==(6000,2400)
        pixels=im.tobytes();im.save(image_path,dpi=(300,300))
    with Image.open(image_path) as im:assert im.tobytes()==pixels
    items=[]
    for path in out.iterdir():
        if path.is_file():items.append({'file':path.name,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    (work/'outputs.json').write_text(json.dumps(items,indent=2),'utf-8')
    print('Created Graphical_Abstract.pptx, Graphical_Abstract.pdf and Graphical_Abstract.png')

if __name__=='__main__':main()
