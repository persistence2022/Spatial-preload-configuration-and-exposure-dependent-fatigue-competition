function export_emf()
root=fileparts(mfilename('fullpath'));addpath(fullfile(root,'code'));files=dir(fullfile(root,'figures','*.fig'));items=cell(numel(files),1);
for k=1:numel(files)
 f=openfig(fullfile(files(k).folder,files(k).name),'invisible');drawnow;out=fullfile(files(k).folder,replace(files(k).name,'.fig','.emf'));
 try,print(f,out,'-dmeta');d=dir(out);items{k}=struct('figure',files(k).name,'success',true,'emf_bytes',d.bytes,'source_reopened',true);
 catch ex,items{k}=struct('figure',files(k).name,'success',false,'error',ex.message);end
 close(f);
end
fatigue.writejson(fullfile(root,'validation','native_emf_export.json'),items);disp(jsonencode(items));
end
