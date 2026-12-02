from pathlib import Path
import argparse,zipfile,hashlib,json
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3]);v=p.parse_args();b=v.root/'05_继承图表与源数据/07_reconstructed_results/FigS33';ppt=b/'FigS33.pptx';z=zipfile.ZipFile(ppt);data={n:z.read(n) for n in z.namelist()};z.close();names=[n for n in data if n.startswith('ppt/media/') and n.endswith('.svg')];assert len(names)==1;source=(b/'S33_quantitative_panels.svg').read_bytes();assert b'Upper free body' not in source;data[names[0]]=source
with zipfile.ZipFile(ppt,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in data.items():z.writestr(n,d)
(b/'S33_exact_embedded_quantitative_layer.json').write_text(json.dumps({'media':names[0],'source_sha256':hashlib.sha256(source).hexdigest(),'pptx_sha256_before_actual_reopen':hashlib.sha256(ppt.read_bytes()).hexdigest(),'next_required_operation':'Actual PowerPoint reopen and final export'},indent=2),'utf-8')
