function check_review_cache
root=fileparts(mfilename('fullpath'));addpath(fullfile(root,'code'));
formal=fullfile(root,'results','formal','full_precision.json');before=fatigue.sha256(formal);
run_stage2('smoke',true);
a=jsondecode(fileread(fullfile(root,'results','smoke','execution.json')));
p=fullfile(root,'results','smoke','full_precision.json');h1=fatigue.sha256(p);
run_stage2('smoke',false);
b=jsondecode(fileread(fullfile(root,'results','smoke','execution.json')));h2=fatigue.sha256(p);
assert(~a.cache_reused && b.cache_reused);
assert(strcmp(a.cache_key,b.cache_key) && strcmp(h1,h2));
assert(strcmp(before,fatigue.sha256(formal)),'Smoke must not modify formal analysis');
fatigue.writejson(fullfile(root,'validation','force_then_reuse_cache_verified.json'),struct('passed',true,'forced',a,'normal',b,'same_result_sha256',h1,'formal_result_unchanged',true,'formal_sha256',before));
fprintf('Forced recomputation followed by verified cache reuse passed\n');
end
