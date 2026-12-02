function report = run_pointwise_weight_envelope(sourceRoot)
                                                                         
                                                                          
                                                                 
if nargin==0, sourceRoot=fileparts(mfilename('fullpath')); end
sourceRoot=char(sourceRoot);
M=jsondecode(fileread(fullfile(sourceRoot,'frozen_pointwise_inputs_manifest.json')));
cache=tempname;
assert(~isfolder(cache) && ~isfile(cache),'Temporary target already exists');
mkdir(cache);
ownedCache=char(java.io.File(cache).getCanonicalPath);
cacheGuard=onCleanup(@()removeOwnedTemporary(ownedCache));
assert(strcmpi(fileSha(fullfile(sourceRoot,M.archive)),M.archive_sha256),'Archive SHA mismatch');
unzip(fullfile(sourceRoot,M.archive),cache);
for k=1:numel(M.entries)
    if iscell(M.entries), e=M.entries{k}; else, e=M.entries(k); end
    p=fullfile(cache,e.zip_member);
    assert(strcmpi(fileSha(p),e.sha256),'Frozen source SHA mismatch');
end
S=readtable(fullfile(sourceRoot,'pointwise_weight_mixture_envelope_segments.csv'),'TextType','string','VariableNamingRule','preserve');
spect=readtable(fullfile(cache,'spectrum_My_11p7m_final_20y.csv'),'TextType','string','VariableNamingRule','preserve');
w=spect.count(spect.count>0); N=numel(w); W=sum(w);
assert(N==1516);
checks=struct('job',{},'branch',{},'population',{},'scenario',{},'position',{},'lambda',{},'max_damage',{},'segment_damage',{},'relative_error',{});
for k=1:height(S)
    pop=S.population(k); token=pop;
    if startsWith(pop,'weld'), token="weld95"; end
    p=fullfile(cache,S.job(k)+"_tower48_all1516",S.branch(k)+"_"+token+"_point_accumulation.csv");
    R=readtable(p,'TextType','string','VariableNamingRule','preserve');
    if pop=="weld_normal", R=R(R.angle_deg==0,:); end
    E=R.("D_equal_bin_"+S.scenario(k))/N;
    C=R.("D_weighted_"+S.scenario(k))/W;
    lo=S.lambda_start(k); hi=S.lambda_end(k);
    tests=(lo+hi)/2; names="midpoint";
    if lo>0, tests(end+1)=lo+min(hi-lo,1-lo)*.001; names(end+1)="right_of_switch"; end
    if hi<1, tests(end+1)=hi-min(hi-lo,hi)*.001; names(end+1)="left_of_switch"; end
    for j=1:numel(tests)
        t=tests(j); v=max((1-t).*E+t.*C);
        expected=(1-t)*S.normalized_equal(k)+t*S.normalized_source(k);
        err=abs(v-expected)/max(abs(expected),realmin);
        assert(err<1e-11,'Full point population and envelope disagree');
        checks(end+1)=struct('job',S.job(k),'branch',S.branch(k),'population',pop,'scenario',S.scenario(k),'position',names(j),'lambda',t,'max_damage',v,'segment_damage',expected,'relative_error',err);
    end
end
T=struct2table(checks);
writetable(T,fullfile(sourceRoot,'MATLAB_pointwise_envelope_full_population_checks.csv'));
report=struct('passed',true,'actual_MATLAB',version,'tested_at',char(datetime('now','Format','yyyy-MM-dd HH:mm:ss')),'checks',height(T),'max_relative_error',max(T.relative_error),'positive_bins',N,'source_count_total_double',W,'scope','Independent full point population scans at segment midpoints and either side of internal switches. Does not verify FE model physics or arbitrary-spectrum kernels.');
fid=fopen(fullfile(sourceRoot,'MATLAB_pointwise_envelope_verification.json'),'w','n','UTF-8');
fwrite(fid,jsonencode(report,'PrettyPrint',true),'char');fclose(fid);
disp(report);
end
function h=fileSha(p)
md=java.security.MessageDigest.getInstance('SHA-256');
fid=fopen(p,'rb'); assert(fid>=0); c=onCleanup(@()fclose(fid));
while true
 b=fread(fid,1048576,'*uint8'); if isempty(b), break; end
 md.update(b);
end
h=lower(reshape(dec2hex(typecast(md.digest(),'uint8'),2).',1,[]));
end

function removeOwnedTemporary(expected)
                                                                
if ~isfolder(expected), return; end
actual=char(java.io.File(expected).getCanonicalPath);
allowed=char(java.io.File(tempdir).getCanonicalPath);
assert(strcmp(actual,expected),'Temporary path identity changed');
assert(startsWith(lower(actual),lower([allowed filesep])) && numel(actual)>numel(allowed)+1,'Temporary path outside designated root');
rmdir(actual,'s');
end
