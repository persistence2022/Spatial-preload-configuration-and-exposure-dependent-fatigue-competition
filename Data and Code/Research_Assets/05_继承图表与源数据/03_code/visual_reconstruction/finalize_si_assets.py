





from pathlib import Path
import argparse, json, hashlib, zipfile, os
import pymupdf
from finalize_vector_canvas import finalize

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(root, captions, index, selected=None, check_only=False, report=None):
    root=Path(root).resolve();captions=Path(captions).resolve();index=Path(index).resolve()
    if os.name=='nt' and not str(root).startswith('\\\\?\\'):
        root=Path('\\\\?\\'+str(root))
    rows=json.loads(index.read_text('utf-8-sig'))['figures']
    bylabel={x['formal_label']:x for x in json.loads(captions.read_text('utf-8-sig'))['figures']}
    chosen=[]
    for item in rows:
        base=root/item['native_base']
        if '05_继承图表与源数据/07_reconstructed_results/' not in base.as_posix():continue
        keys={base.name,item['formal_label'],item['stable_id']}
        if selected and not keys.intersection(selected):continue
        chosen.append((item,base))
    if selected:
        matched={v for item,b in chosen for v in (b.name,item['formal_label'],item['stable_id'])}
        missing=set(selected)-matched
        if missing:raise ValueError('Unknown or unsupported selected assets: '+repr(sorted(missing)))
    if not chosen:raise ValueError('No registered SI assets selected')
    output=[]
    for item,base in chosen:
        base.resolve().relative_to(root)
        pdf=base.with_suffix('.pdf');emf=base.with_suffix('.emf')
        if not pdf.is_file() or not emf.is_file():raise FileNotFoundError(str(base))
        label=item['formal_label']
        if label not in bylabel:raise KeyError('Missing authoritative caption '+label)
        caption=bylabel[label]['formal_caption']
        if not caption.strip().startswith(label+'.'):raise ValueError('Caption label mismatch '+label)
        native=[base.with_suffix(s) for s in ('.fig','.pptx','.svg') if base.with_suffix(s).is_file()]
        if not native:raise FileNotFoundError('No native source '+str(base))
        ppt_check=None
        if label=='Figure S23':
            ppt=base.with_suffix('.pptx');svg=base.parent/'S33_quantitative_panels.svg'
            with zipfile.ZipFile(ppt) as z:
                used=[n for n in z.namelist() if n.startswith('ppt/media/') and n.endswith('.svg')]
                if len(used)!=1 or z.read(used[0])!=svg.read_bytes():raise ValueError('S23 quantitative SVG binding differs')
                slide=z.read('ppt/slides/slide1.xml')
                if b'Upper free body' not in slide or b'Port 1' not in slide:raise ValueError('S23 native diagram text missing')
            ppt_check={'embedded_quantitative_svg_exact':True,'native_free_body_text_present':True,
                       'pptx_sha256':digest(ppt),'required_source_export_order':'MATLAB extraction, native PowerPoint construction, exact SVG binding, actual PowerPoint reopen/export, final verification'}
        doc=pymupdf.open(pdf);page=doc[0]
        if len(doc)!=1:raise ValueError('Expected one-page export')
        height=float(item['height_mm']);before=[page.rect.width*25.4/72,page.rect.height*25.4/72]
        if abs(before[0]-183)>.3 or abs(before[1]-height)>.3:raise ValueError('Unexpected canvas '+label)
        doc.close()
        q={'formal_label':label,'stable_id':item['stable_id'],'native_base':item['native_base'],
           'caption_source':str(captions),'caption_entry':label,
           'caption_entry_sha256':hashlib.sha256(caption.encode('utf-8')).hexdigest(),
           'panel_labels':item['panel_labels'],'native_sources':[str(p.relative_to(root)) for p in native],
           'pdf_sha256_before':digest(pdf),'emf_sha256_before':digest(emf),
           'legacy_caption_file_required':False,'powerpoint_composition_check':ppt_check}
        if not check_only:
            q['canvas_finalization']=finalize(pdf,emf,183,height)
            if q['canvas_finalization']['pdf_images']!=0:raise ValueError('Unexpected raster image '+label)
        q['pdf_sha256_after']=digest(pdf);q['emf_sha256_after']=digest(emf);output.append(q)
    result={'passed':True,'operation':'read-only coverage check' if check_only else 'physical vector canvas finalization',
            'asset_count':len(output),'caption_file_sha256':digest(captions),'source_index_sha256':digest(index),
            'actual_Office_run':False,'new_FE_run':False,'assets':output}
    if report:
        report=Path(report);report.parent.mkdir(parents=True,exist_ok=True)
        report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf-8')
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[3])
    p.add_argument('--captions',type=Path)
    p.add_argument('--index',type=Path)
    p.add_argument('--ids',nargs='*')
    p.add_argument('--check-only',action='store_true')
    p.add_argument('--report',type=Path)
    a=p.parse_args();root=a.root.resolve()
    q=run(root,a.captions or root.parent.parent/'Figure_Captions.json',a.index or root/'figure_source_index.json',a.ids,a.check_only,a.report)
    print(json.dumps({k:v for k,v in q.items() if k!='assets'},ensure_ascii=False))

if __name__=='__main__':main()
