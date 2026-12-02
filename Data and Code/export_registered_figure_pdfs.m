function export_registered_figure_pdfs(jobsPath,receiptPath)
jobs=jsondecode(fileread(jobsPath));records=struct([]);
for k=1:numel(jobs)
 j=jobs(k);h=openfig(j.source,'invisible');original=channels(h);changed=0;
 if strcmp(j.label,'Figure S6')
  tt=findall(h,'Type','text');for t=reshape(tt,1,[])
   if ischar(t.String)&&strcmp(t.String,'Allowable elastic slip fraction, F_{f}')
    t.String='Allowable elastic slip fraction, {\it F}_{\rm f}';t.Interpreter='tex';changed=changed+1;
   end
  end
 elseif strcmp(j.label,'Figure S7')
  aa=findall(h,'Type','axes');for a=reshape(aa,1,[])
   s=string(a.XTickLabel);if any(s=="F_x")&&any(s=="F_y")&&any(s=="F_z")
    s(s=="F_x")="{\it F}_{\it x}";s(s=="F_y")="{\it F}_{\it y}";s(s=="F_z")="{\it F}_{\it z}";
    a.XTickLabel=cellstr(s);a.TickLabelInterpreter='tex';changed=changed+3;
   end
  end
 elseif strcmp(j.label,'Figure S8')
  tt=findall(h,'Type','text');for t=reshape(tt,1,[])
   if ischar(t.String)
    old=t.String;new=coordinate_indices(old);
    if ~strcmp(old,new),t.String=new;t.Interpreter='tex';changed=changed+1;end
   end
  end
  aa=findall(h,'Type','axes');for a=reshape(aa,1,[])
   old=cellstr(string(a.XTickLabel));new=old;
   for z=1:numel(old),new{z}=coordinate_indices(old{z});changed=changed+~strcmp(old{z},new{z});end
   if ~isequal(old,new),a.XTickLabel=new;a.TickLabelInterpreter='tex';end
  end
 elseif strcmp(j.label,'Figure S32')
  ll=findall(h,'Type','legend');for l=reshape(ll,1,[])
   old=cellstr(string(l.String));new=old;
   for z=1:numel(old),new{z}=thickness_variable(old{z});changed=changed+~strcmp(old{z},new{z});end
   l.String=new;l.Interpreter='tex';
  end
  objs=findall(h);for obj=reshape(objs,1,[])
   if isprop(obj,'DisplayName')&&ischar(obj.DisplayName),obj.DisplayName=thickness_variable(obj.DisplayName);end
  end
 end
 after=channels(h);assert(isequal(original,after),'Numeric graphic channels changed');
 assert(changed==j.expected_changes,'Unexpected mathematical label state');
 h.InvertHardcopy='off';drawnow;
 if changed>0,savefig(h,[j.output '.fig']);print(h,[j.output '.emf'],'-dmeta');print(h,[j.output '.svg'],'-dsvg');end
 old=h.Units;h.Units='centimeters';canvas=h.Position(3:4)*10;h.Units=old;
 export_pdf_with_embedded_fonts(h,[j.output '.pdf']);
 r=struct('label',j.label,'source',j.source,'output',j.output,'canvas_mm',canvas,'math_label_changes',changed,'numeric_channels_unchanged',true,'numeric_channel_count',numel(original),'numeric_channel_signatures',{original});
 if isempty(records),records=r;else,records(k)=r;end
 close(h);disp(['Exported ' j.label]);
end
fid=fopen(receiptPath,'w','n','UTF-8');fwrite(fid,jsonencode(records),'char');fclose(fid);
end
function out=channels(h)
out={};objs=findall(h);props={'XData','YData','ZData','CData','Vertices','Faces','UData','VData','WData','Value','BinEdges','BinCounts'};
for k=1:numel(objs),v=objs(k);for z=1:numel(props),p=props{z};if isprop(v,p),try,a=v.(p);if isnumeric(a)||islogical(a),md=java.security.MessageDigest.getInstance('SHA-256');md.update(getByteStreamFromArray(a));sha=lower(reshape(dec2hex(typecast(md.digest(),'uint8'))',1,[]));out{end+1}=[v.Type '|' p '|' sha];end;catch,end,end,end,end
out=sort(out);
end

function s=coordinate_indices(s)
for component={'x','y','z'}
 c=component{1};
 for variable={'F','M'}
  v=variable{1};s=strrep(s,['{\it ' v '}_' c],['{\it ' v '}_{\it ' c '}']);
  if strcmp(s,[v '_' c]),s=['{\it ' v '}_{\it ' c '}'];end
 end
end
end
function s=thickness_variable(s)
if strcmp(s,'IIW, 0.4t / 1.0t'),s='IIW, 0.4{\it t} / 1.0{\it t}';end
if strcmp(s,'DNV A, 0.5t / 1.5t'),s='DNV A, 0.5{\it t} / 1.5{\it t}';end
end
