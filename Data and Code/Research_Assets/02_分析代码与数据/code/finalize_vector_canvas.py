






from pathlib import Path
import argparse, hashlib, json, struct
import pymupdf

def digest(b): return hashlib.sha256(b).hexdigest()
def finalize(pdf,emf,width,height):
    pdf,emf=Path(pdf),Path(emf)
    pb=pdf.read_bytes();eb=emf.read_bytes()
    d=pymupdf.open(stream=pb,filetype='pdf');assert len(d)==1
    p=d[0];before=[p.rect.width*25.4/72,p.rect.height*25.4/72]
    want=pymupdf.Rect(0,0,width*72/25.4,height*72/25.4)
    assert abs(before[0]-width)<.3 and abs(before[1]-height)<.3, (before,width,height)
                                                                             
    p.set_mediabox(want)                                                
    newpdf=d.tobytes(garbage=4,deflate=False);d.close();pdf.write_bytes(newpdf)
    typ,header=struct.unpack_from('<II',eb,0);assert typ==1 and header>=88
    bounds=struct.unpack_from('<4i',eb,8);frame=struct.unpack_from('<4i',eb,24)
    devpx=struct.unpack_from('<2i',eb,72)
    ew=bounds[2]-bounds[0];eh=bounds[3]-bounds[1];assert ew>0 and eh>0
    new=bytearray(eb);struct.pack_into('<4i',new,24,0,0,round(width*100),round(height*100))
                                                                             
                                                                        
    um=[round(devpx[0]*width/ew*1000),round(devpx[1]*height/eh*1000)]
    struct.pack_into('<2i',new,80,round(um[0]/1000),round(um[1]/1000))
    if header>=108:struct.pack_into('<2i',new,100,*um)
    assert eb[header:]==new[header:]
    emf.write_bytes(new)
    dd=pymupdf.open(pdf);page=dd[0];images=len(page.get_images());sizes=sorted(set(round(s['size'],3) for b in page.get_text('dict')['blocks'] if 'lines' in b for line in b['lines'] for s in line['spans']))
    result={'passed':True,'pdf_width_mm':page.rect.width*25.4/72,'pdf_height_mm':page.rect.height*25.4/72,'emf_width_mm':round(width*100)/100,'emf_height_mm':round(height*100)/100,'before_pdf_mm':before,'before_emf_frame_01mm':frame,'unchanged_emf_drawing_records_sha256':digest(eb[header:]),'unchanged_emf_drawing_record_bytes':len(eb)-header,'pdf_content_transform_applied':False,'pdf_images':images,'pdf_font_sizes_pt':sizes,'before_pdf_sha256':digest(pb),'before_emf_sha256':digest(eb),'pdf_sha256':digest(pdf.read_bytes()),'emf_sha256':digest(emf.read_bytes()),'basis':'Actual editable MATLAB figure canvas. Physical frame and blank PDF page bounds only.'}
    dd.close();pdf.with_suffix('.canvas_verified.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--pdf',required=True);a.add_argument('--emf',required=True);a.add_argument('--width-mm',type=float,required=True);a.add_argument('--height-mm',type=float,required=True);v=a.parse_args();print(json.dumps(finalize(v.pdf,v.emf,v.width_mm,v.height_mm)))
