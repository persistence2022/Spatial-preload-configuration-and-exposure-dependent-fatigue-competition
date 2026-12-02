function report = run_project(mode)
                                                                 
                                                                           
                                                                            
if nargin==0, mode="all"; end
mode=string(mode);
assert(isscalar(mode) && any(mode==["all","modules","smoke","formal","verify_sources"]));
root=fileparts(mfilename('fullpath'));
analysis=fullfile(root,'02_分析代码与数据');
source=fullfile(root,'03_来源与材料点包络');
oldPath=path; c=onCleanup(@()path(oldPath));
addpath(analysis,source);
t=tic;
if mode=="all", modes=["modules","smoke","formal"];
elseif mode=="verify_sources", modes=strings(0,1);
else, modes=mode; end
if mode=="all",check_review_rejections;end
for k=1:numel(modes)
    run_stage2(modes(k),true);
end
if mode=="all" || mode=="formal",audit_figures;end
if mode=="all",check_review_cache;end
sourceReport=struct;
if mode=="all" || mode=="verify_sources"
    [status,raw]=system(sprintf('powershell -NoProfile -ExecutionPolicy Bypass -File "%s"',fullfile(analysis,'code','resource_gate.ps1')));
    assert(status==0,'Live memory measurement failed');
    preflight=jsondecode(raw);
    assert(preflight.physical_used_percent<=85,'Memory gate not met');
    sourceReport=run_pointwise_weight_envelope(source);
    sourceReport.preflight=preflight;
end
spatialReport=struct;
if mode=="all"
    addpath(fullfile(root,'11_空间预紧实测分析'));
    spatialReport=run_spatial_retained();
end
concentrationReport=struct;cycleReport=struct;
if mode=="all" || mode=="formal"
    addpath(fullfile(root,'13_谱暴露与损伤集中'),fullfile(root,'14_循环激活机制'));
    concentrationReport=analyze_spectrum_concentration();
    render_spectrum_concentration();
    cycleReport=render_cycle_activation();
end
report=struct('mode',mode,'passed',true,'MATLAB_version',version,'elapsed_seconds',toc(t),'new_FE_jobs',0,'force_recompute',true,'source_check',sourceReport,'retained_preload_check',spatialReport,'concentration_check',concentrationReport,'cycle_activation_render',cycleReport,'scope','Existing project deterministic data. Independent implementation validation does not establish physical validation.');
out=fullfile(root,'06_验证记录');if ~isfolder(out),mkdir(out);end
fid=fopen(fullfile(out,'统一入口实际执行.json'),'w','n','UTF-8');assert(fid>=0);
fwrite(fid,jsonencode(report,'PrettyPrint',true),'char');fclose(fid);
disp(report);
end
