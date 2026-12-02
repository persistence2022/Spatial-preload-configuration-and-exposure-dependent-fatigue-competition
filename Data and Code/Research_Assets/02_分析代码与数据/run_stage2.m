function run_stage2(mode,forceRecompute)
                                                        
if nargin<1, mode="formal"; end
if nargin<2, forceRecompute=false; end
assert(any(mode==["modules","smoke","formal"]),'Mode must be modules, smoke or formal');
root=fileparts(mfilename('fullpath'));addpath(fullfile(root,'code'));
cfg=jsondecode(fileread(fullfile(root,'config','analysis.json')));
fatigue.validate_config(cfg);
assert(isscalar(forceRecompute) && islogical(forceRecompute),'forceRecompute must be a logical scalar');
cfg.force_recompute=cfg.force_recompute||forceRecompute;
rng(cfg.seed,'twister');
out=fullfile(root,'results',char(mode));if ~isfolder(out),mkdir(out);end
diary(fullfile(out,'matlab_run.log')); cleanup=onCleanup(@()diary('off'));
fprintf('Analysis mode %s, %s, %s\n',mode,version,datetime('now'));
[status,raw]=system(sprintf('powershell -NoProfile -ExecutionPolicy Bypass -File "%s"',fullfile(root,'code','resource_gate.ps1')));assert(status==0,'Live physical-memory measurement failed');
preflight=jsondecode(raw);fatigue.writejson(fullfile(out,'resource_preflight.json'),preflight);
assert(preflight.physical_used_percent<=cfg.physical_memory_used_max_percent,'Memory start gate not met');
files=[dir(fullfile(root,'data','*.csv'));dir(fullfile(root,'data','*.json'));dir(fullfile(root,'code','**','*.m'));dir(fullfile(root,'code','*.ps1'));dir(fullfile(root,'config','*.json'));dir(fullfile(root,'run_stage2.m'));dir(fullfile(root,'render_reconstructed.m'));dir(fullfile(root,'code','*.py'))];
bindings=struct('relative',{},'sha256',{});
for k=1:numel(files)
 p=fullfile(files(k).folder,files(k).name);bindings(k)=struct('relative',erase(p,[root filesep]),'sha256',fatigue.sha256(p));
end
cacheCfg=rmfield(cfg,'force_recompute');
cacheKey=fatigue.digest(char(mode)+"|"+jsonencode(bindings)+"|"+jsonencode(cacheCfg)+"|"+version);
fatigue.writejson(fullfile(out,'input_code_config_binding.json'),struct('cache_key',cacheKey,'bindings',bindings,'effective_configuration',cfg,'force_recompute_override',logical(forceRecompute)));
t=tic;fatigue.validate_modules();
T=readtable(fullfile(root,'data','spectrum_competition_63.csv'),'TextType','string');
S=readtable(fullfile(root,'data','spatial_resistance_competition_36.csv'),'TextType','string');
fatigue.validate_inputs(T,S);
if mode=="modules"
 fatigue.writejson(fullfile(out,'execution.json'),struct('mode',mode,'passed',true,'release',version('-release'),'seconds',toc(t),'cache_key',cacheKey));return
elseif mode=="smoke"
 T=T(T.resistance=="EC3" & T.branch=="actual_path",:);S=S(S.resistance=="EC3",:);
end
cacheFile=fullfile(out,'derived_cache.mat');reused=false;
if isfile(cacheFile) && ~cfg.force_recompute
 old=load(cacheFile,'cacheKey','R');if strcmp(old.cacheKey,cacheKey),R=old.R;reused=true;end
end
if ~reused,R=fatigue.analyze(T,S,cfg);save(cacheFile,'R','cacheKey');end
names=fieldnames(R);
for k=1:numel(names)
 if istable(R.(names{k})),fatigue.writecsvfull(R.(names{k}),fullfile(out,[names{k} '.csv']));end
end
full=struct;for k=1:numel(names),if istable(R.(names{k})),full.(names{k})=table2struct(R.(names{k}));else,full.(names{k})=R.(names{k});end,end
fatigue.writejson(fullfile(out,'full_precision.json'),full);
analysisSeconds=toc(t);
if mode=="formal",fatigue.review_analysis(R,root,false);end
nfig=0;if cfg.figures && mode=="formal",nfig=render_reconstructed(root);end
summary=struct('mode',mode,'passed',true,'release',version('-release'),'version',version,'analysis_seconds',analysisSeconds,'total_seconds',toc(t),'cache_key',cacheKey,'cache_reused',reused,'source_spectrum_rows',height(T),'source_spatial_rows',height(S),'independent_specimens',0,'new_FE_jobs',0,'figures_exported',nfig,'random_sampling',false);
fatigue.writejson(fullfile(out,'execution.json'),summary);disp(jsonencode(summary));
end
