from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, json, shutil, subprocess, struct, pypdf

def publish(target):
    root = Path(__file__).resolve().parents[2]
    script = Path(__file__).with_name('Publish_Supplementary.ps1')
    entries = json.loads((root/'Figure_Register.json').read_text(encoding='utf-8-sig'))['figures']
    target = target.resolve()
    target.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp:
        source = Path(tmp)/'input'
        source.mkdir()
        dest = Path(tmp)/'output'
        for r in entries:
            if not any(p.endswith(script.name) for p in r['reconstruction_code_paths']):
                continue
            svg = next(root/p['path'] for p in r['source_files'] if p['format']=='svg')
            number = int(r['formal_label'].split('S')[-1])
            for ext in ('svg','pdf','emf'):
                shutil.copyfile(svg.with_suffix('.'+ext),source/f'FigureS{number:02d}.{ext}')
        assert len(list(source.glob('*.svg')))==12
        subprocess.run(['pwsh','-NoProfile','-File',str(script),'-InputDirectory',str(source),'-Destination',str(dest)],check=True)
        for item in source.glob('*.svg'):
            name=item.stem
            old=item.with_suffix('.emf').read_bytes()
            new=bytearray((dest/(name+'.emf')).read_bytes())
            bounds=lambda data:struct.unpack_from('<4i',data,8)
            if max(abs(a-b) for a,b in zip(bounds(old),bounds(new)))>1 or old[72:80]!=new[72:80]:
                raise ValueError('Incompatible EMF device bounds for '+name)
            if min(struct.unpack_from('<i',d,4)[0] for d in (old,new))<108:
                raise ValueError('EMF header is incomplete')
            for first,last in [(24,40),(80,88),(100,108)]:
                new[first:last]=old[first:last]
            (target/(name+'.emf')).write_bytes(new)
            page=pypdf.PdfReader(dest/(name+'.pdf')).pages[0]
            frame=pypdf.PdfReader(item.with_suffix('.pdf')).pages[0].mediabox
            if max(abs(float(a)-float(b)) for a,b in zip(page.mediabox,frame))>1:
                raise ValueError('Unexpected page size for '+name)
            page.mediabox=page.cropbox=page.bleedbox=page.artbox=page.trimbox=frame
            w=pypdf.PdfWriter()
            w.add_page(page)
            w.metadata=None
            w.write(target/(name+'.pdf'))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output-dir',type=Path,required=True)
    publish(p.parse_args().output_dir)
