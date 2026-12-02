function audit_figures()
                                                                            
                                                                            
root=fileparts(mfilename('fullpath'));project=fileparts(root);addpath(fullfile(root,'code'));
contract=jsondecode(fileread(fullfile(root,'config','figure_panel_contract.json')));
expected=containers.Map('KeyType','char','ValueType','double');isactive=containers.Map('KeyType','char','ValueType','logical');
activeInThisModule=0;
for j=1:numel(contract.figures)
 r=contract.figures(j);name=char(r.figure);assert(~isKey(expected,name),'Duplicate source figure');
 expected(name)=r.panels;isactive(name)=r.active;activeInThisModule=activeInThisModule+double(r.active);
end
assert(expected.Count==contract.expected_native_figures && activeInThisModule==contract.expected_active_figures,'Packaged figure contract mismatch');
assert(activeInThisModule==10,'Effective active-asset coverage changed');
files=dir(fullfile(root,'figures','*.fig'));assert(numel(files)==expected.Count,'Missing or unexpected source figure');
report=cell(numel(files),1);seen=strings(0,1);
for k=1:numel(files)
 [~,name]=fileparts(files(k).name);assert(isKey(expected,name),'Unregistered native figure');seen(end+1)=string(name);
 f=openfig(fullfile(files(k).folder,files(k).name),'invisible');cleanup=onCleanup(@()close(f));drawnow;
 f.Units='centimeters';assert(abs(f.Position(3)-18.3)<1e-10);
 allaxes=findall(f,'Type','axes');dataAxes=gobjects(0);aux={};
 labels=strings(0,1);
 for j=1:numel(allaxes)
  a=allaxes(j);tags=findall(a,'Type','text','Tag','PanelLabel');
  if ~isempty(tags)
   assert(numel(tags)==1,'Every data panel needs exactly one label');
   tag=tags(1);assert(tag.FontSize==9 && strcmp(tag.FontWeight,'bold') && strcmp(tag.FontName,'Times New Roman'));
   assert(strcmp(tag.Units,'normalized') && max(abs(tag.Position(1:2)-[0 1.035]))<1e-10);
   assert(a.FontSize==8 && a.XLabel.FontSize==8 && a.YLabel.FontSize==8 && a.LineWidth==.65);
   labels(end+1)=string(tag.String);dataAxes(end+1)=a;
  else
                                                                    
                                                                           
   patches=findall(a,'Type','patch');lines=findall(a,'Type','line');
   assert(a.Position(4)<=.03 && isempty(a.YTick) && numel(patches)==64 && isempty(lines),'Unlabelled axis is not a registered vector colour scale');
   assert(contains(string(a.XLabel.String),"Log") || contains(string(a.XLabel.String),"log"),'Unexpected auxiliary-axis meaning');
   aux{end+1}=struct('role','native_vector_colour_scale','patches',64,'position',a.Position,'label',string(a.XLabel.String));
  end
 end
 count=expected(name);want=string(arrayfun(@(j)sprintf('(%c)','a'+j),0:count-1,'UniformOutput',false));
 assert(numel(dataAxes)==count,'Wrong number of scientific panels');
 assert(numel(unique(labels))==count && isequal(sort(labels(:)),sort(want(:))),'Missing, duplicated or unordered-set panel labels');
 legends=findall(f,'Type','legend');for j=1:numel(legends),assert(legends(j).FontSize==8);end
 obj=findall(f,'-property','XData','-property','YData');series=cell(numel(obj),1);
 for j=1:numel(obj),series{j}=struct('type',class(obj(j)),'x',{obj(j).XData},'y',{obj(j).YData});end
 texts=findall(f,'Type','text');textStrings={};for j=1:numel(texts),s=string(texts(j).String);textStrings{end+1}=char(join(s,' '));end
 report{k}=struct('figure',files(k).name,'active_publication_asset',isactive(name),'expected_scientific_panels',count,'actual_scientific_panels',numel(dataAxes),'total_native_axes',numel(allaxes),'auxiliary_axes',{aux},'native_legends',numel(legends),'panel_labels',{cellstr(sort(labels))},'graphics_series',{series},'text_objects',{textStrings},'actual_source_reopened',true,'width_mm',183,'native_fig_sha256',fatigue.sha256(fullfile(files(k).folder,files(k).name)));
 clear cleanup
end
assert(numel(unique(seen))==expected.Count);
fatigue.writejson(fullfile(root,'validation','native_figure_readback.json'),struct('passed',true,'figure_panel_contract_sha256',fatigue.sha256(fullfile(root,'config','figure_panel_contract.json')),'active_assets_in_module',activeInThisModule,'retained_native_source_figures',numel(files),'figures',{report}));
fprintf('Reopened %d source figures. Checked %d effective assets using their own panel contracts and auxiliary-axis roles.\n',numel(files),activeInThisModule);
end
