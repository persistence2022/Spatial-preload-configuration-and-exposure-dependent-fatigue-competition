"""Bind the degree-symbol runs to Times New Roman and remove editing metadata.

This modifies package XML, not scientific data or shapes.  Open the resulting
PPTX in PowerPoint read-only and export its PDF to verify the actual rendering.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET
import zipfile


def sha(b):
    return hashlib.sha256(b).hexdigest()


def unpack(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        return {n:z.read(n) for n in z.namelist()}


def modify(pptx, receipt):
    before=pptx.read_bytes(); parts=unpack(before)
    slide_name='ppt/slides/slide1.xml'
    text=parts[slide_name].decode('utf-8')
    targets={'sector45_label','sector225_label','ratio_axis_label'}
    changes=[]
    for match in list(re.finditer(r'<p:sp\b.*?</p:sp>',text,re.S)):
        block=match[0]
        namem=re.search(r'<p:cNvPr\b[^>]*\bname="([^"]+)"',block)
        if not namem or namem[1] not in targets:continue
        name=namem[1]
        def patch_run(m):
            run=m[0]
            if '°' not in run:return run
            rp=re.search(r'<a:rPr\b.*?</a:rPr>',run,re.S)
            if not rp or 'typeface="Times New Roman"' not in rp[0]:
                raise ValueError('Expected an existing Times New Roman degree run')
            old=rp[0]; new=old
            if re.search(r'\baltLang="[^"]*"',new):
                new=re.sub(r'\baltLang="[^"]*"','altLang="en-US"',new,count=1)
            else:new=new.replace('<a:rPr ','<a:rPr altLang="en-US" ',1)
            if '<a:ea ' in new:
                new=re.sub(r'<a:ea\b[^>]*/>','<a:ea typeface="Times New Roman"/>',new,count=1)
            else:
                new,n=re.subn(r'(<a:latin\b[^>]*/>)',r'\1<a:ea typeface="Times New Roman"/>',new,count=1)
                if n!=1:raise ValueError('Expected one Latin font declaration')
            changes.append({'shape':name,'before_rPr':old,'after_rPr':new,'degree_count':run.count('°')})
            return run.replace(old,new,1)
        newblock=re.sub(r'<a:r>.*?</a:r>',patch_run,block,flags=re.S)
        if text.count(block)!=1:raise ValueError('Ambiguous shape block')
        text=text.replace(block,newblock,1)
    if {x['shape'] for x in changes}!=targets or sum(x['degree_count'] for x in changes)!=4:
        raise ValueError('The three degree text shapes and four degree characters were not all identified')
    replacement={slide_name:text.encode('utf-8')}
    removed=[]
    for part,names in [('docProps/core.xml',['cp:lastModifiedBy','cp:revision','dcterms:created','dcterms:modified','cp:lastPrinted']),
                       ('docProps/app.xml',['TotalTime','Company','Manager'])]:
        raw=parts[part].decode('utf-8')
        for name in names:
            pat=re.compile(r'<'+re.escape(name)+r'\b[^>]*(?:/>|>.*?</'+re.escape(name)+r'>)',re.S)
            for m in pat.finditer(raw):removed.append({'part':part,'field':name,'before_xml':m[0]})
            raw=pat.sub('',raw)
        ET.fromstring(raw)
        replacement[part]=raw.encode('utf-8')
                                                                  
    ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
    oldroot=ET.fromstring(parts[slide_name]);newroot=ET.fromstring(replacement[slide_name])
    for tag in ['a:t','m:t']:
        if [x.text for x in oldroot.findall('.//'+tag,ns)] != [x.text for x in newroot.findall('.//'+tag,ns)]:
            raise AssertionError('A visible text or mathematics character changed')
    out=io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(before)) as zin,zipfile.ZipFile(out,'w') as zout:
        zout.comment=zin.comment
        for info in zin.infolist():zout.writestr(info,replacement.get(info.filename,zin.read(info)))
    after=out.getvalue(); afterparts=unpack(after)
    diff=[k for k in parts if parts[k]!=afterparts[k]]
    if any(k not in replacement for k in diff):raise AssertionError('Unexpected package mutation')
    workbook='ppt/embeddings/Microsoft_Excel_Worksheet.xlsx'
    assert parts[workbook]==afterparts[workbook]
    assert parts['ppt/charts/chart1.xml']==afterparts['ppt/charts/chart1.xml']
    receipt.parent.mkdir(parents=True,exist_ok=True)
    archive=receipt.parent/'Graphical_Abstract_font_metadata_originals'
    archive.mkdir(exist_ok=True)
    oldpath=archive/(pptx.stem+'_'+sha(before)[:16]+'.pptx')
    if oldpath.exists() and oldpath.read_bytes()!=before:raise FileExistsError('Archive collision')
    if not oldpath.exists():oldpath.write_bytes(before)
    if pptx.read_bytes()!=before:raise RuntimeError('Concurrent source modification')
    fd,tmp=tempfile.mkstemp(prefix=pptx.stem+'_fonts_',suffix='.pptx',dir=pptx.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(after)
        os.replace(tmp,pptx)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    report={'operation':'Explicit east-Asian font binding for four degree symbols and removal of editing metadata',
            'pptx':str(pptx.resolve()),'before_sha256':sha(before),'after_sha256':sha(after),
            'source_archive':str(oldpath.resolve()),'source_archive_sha256':sha(oldpath.read_bytes()),
            'font_changes':changes,'removed_editing_metadata':removed,'changed_parts':diff,
            'all_other_members_byte_identical':True,'all_visible_and_math_text_unchanged':True,
            'native_chart_and_exact_embedded_workbook_byte_identical':True,
            'application_version_preserved':'16.0000','creator_preserved':True,
            'notes_and_comments_not_modified':True,'actual_readonly_PowerPoint_export_required':True}
    receipt.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['before_sha256','after_sha256','changed_parts','all_other_members_byte_identical','native_chart_and_exact_embedded_workbook_byte_identical']},indent=2))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pptx',required=True,type=Path);ap.add_argument('--receipt',required=True,type=Path)
    a=ap.parse_args();modify(a.pptx,a.receipt)
