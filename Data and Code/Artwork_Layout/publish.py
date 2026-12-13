from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET
import argparse, os, shutil, subprocess, sys
from layout import prepare, SOURCES

def clean(file):
    with ZipFile(file) as z:
        parts = {name:z.read(name) for name in z.namelist()}
    for key in ('docProps/core.xml', 'docProps/app.xml'):
        if key not in parts:
            continue
        doc = ET.fromstring(parts[key])
        for tag in list(doc):
            if ET.QName(tag).localname in {'revision','creator','lastModifiedBy','created','modified','lastPrinted','TotalTime','Company','Manager'}:
                doc.remove(tag)
        parts[key] = ET.tostring(doc,encoding='UTF-8',xml_declaration=True,standalone=True)
    temp = file.with_suffix('.partial')
    with ZipFile(temp,'x',ZIP_DEFLATED) as z:
        for name,b in parts.items():
            z.writestr(name,b)
    temp.replace(file)

def publish(root, out, keys, pwsh, composition=None):
    if os.name!='nt':
        raise OSError('Microsoft PowerPoint for Windows is required')
    if not pwsh:
        raise FileNotFoundError('PowerShell 7 is required')
    root = root.resolve()
    out = out.resolve()
    if root==out or root in out.parents:
        raise ValueError('Choose an output directory outside the input package')
    if composition and len(keys)!=1:
        raise ValueError('Select a single figure with --composition')
    code = root if root.name=='Data and Code' else root/'Data and Code'
    sources = {}
    for key in keys:
        source = composition or code/SOURCES[key]
        if not source.is_file():
            raise FileNotFoundError(source)
        sources[key] = source
    out.mkdir(parents=True,exist_ok=False)
    for key,source in sources.items():
        prepare(key, source, out/(key+'.pptx'))
    subprocess.run([str(pwsh),'-NoProfile','-File',str(Path(__file__).with_name('export.ps1')),'-OutputDirectory',str(out)],check=True)
    for key in keys:
        for suffix in ['.pdf','.emf','.pptx']:
            target = out/(key+suffix)
            if not target.is_file() or not target.stat().st_size:
                raise FileNotFoundError(target)
        clean(out/(key+'.pptx'))

if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--package-root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--figure',choices=sorted(SOURCES))
    ap.add_argument('--composition',type=Path)
    ap.add_argument('--powershell',default=shutil.which('pwsh'))
    a = ap.parse_args()
    publish(a.package_root,a.output_dir,[a.figure] if a.figure else list(SOURCES),a.powershell,a.composition)

