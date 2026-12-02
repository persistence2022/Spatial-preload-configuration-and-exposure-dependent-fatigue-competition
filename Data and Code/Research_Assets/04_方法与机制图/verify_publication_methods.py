from pathlib import Path
import json,zipfile,struct,hashlib,sys
import fitz
from lxml import etree
R=Path(__file__).resolve().parent.parent;A=R/'Reconstruction_Support/visual_reconstruction';P=R/'04_方法与机制图';ns={'m':'http://schemas.openxmlformats.org/officeDocument/2006/math','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
sys.path.insert(0,str(R/'05_继承图表与源数据/03_code/visual_reconstruction'))
from finalize_vector_canvas import finalize
specs={f['id']:f for f in json.loads((P/'publication_layouts.json').read_text('utf8'))}
rows=[];checks=[]
for group,id,assets,labels in [('M01','Figure01_Method',['Figure01_Method'],'abcde'),('M08','Mechanism02_Selection',['Scheme S1','Mechanism02_Selection'],'abcd'),('M09','Figure03_MechanicalInterpretation',['Fig. 3','Mechanism04_MechanicsAndAssessment'],'abc')]:
 base=P/id;actual=finalize(base.with_suffix('.pdf'),base.with_suffix('.emf'),183,specs[id]['height']*25.4/72);actual['basis']='Actual editable PowerPoint figure canvas. Frame metadata and blank page boundary only.';base.with_suffix('.canvas_verified.json').write_text(json.dumps(actual,indent=2),'utf8');pdf=fitz.open(base.with_suffix('.pdf'));page=pdf[0];b=base.with_suffix('.emf').read_bytes();frame=struct.unpack_from('<4i',b,24);x=etree.fromstring(zipfile.ZipFile(base.with_suffix('.pptx')).read('ppt/slides/slide1.xml'));assert len(page.get_images())==0;assert abs(page.rect.width*25.4/72-183)<.001
 eq=len(x.findall('.//m:oMath',ns));assert eq>0
 check=dict(id=id,width_mm=page.rect.width*25.4/72,height_mm=page.rect.height*25.4/72,pdf_images=0,emf_frame_01mm=frame,native_math=eq,shape_nodes=len(x.findall('.//p:sp',ns)),native_pictures=len(x.findall('.//p:pic',ns)),panel_labels=list(labels),sha256={ext:hashlib.sha256(base.with_suffix(ext).read_bytes()).hexdigest() for ext in ['.pptx','.pdf','.emf']});checks.append(check)
 rows.append(dict(group_id=group,asset_ids=assets,native_base=str(base.relative_to(R)).replace('\\','/'),caption_source=str((P/(id+'_caption.md')).relative_to(R)).replace('\\','/'),panel_labels=list(labels),status='source_frozen_for_independent_review',change='Native project geometry and pointwise mathematical dependency replace text-card workflow. Actual PowerPoint edit, OMML and vector export verified.'))
previous=json.loads((A/'reconstructed_asset_manifest.json').read_text('utf8')) if (A/'reconstructed_asset_manifest.json').exists() else [];rows=rows+[v for v in previous if v['group_id'] not in ['M01','M08','M09']]
(A/'method_reconstruction_verified.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),'utf8');(A/'reconstructed_asset_manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),'utf8');print(json.dumps(checks,ensure_ascii=True)[:900])