function check_review_rejections()
root=fileparts(mfilename('fullpath'));addpath(fullfile(root,'code'));
T=readtable(fullfile(root,'data','spectrum_competition_63.csv'),'TextType','string');S=readtable(fullfile(root,'data','spatial_resistance_competition_36.csv'),'TextType','string');cfg=jsondecode(fileread(fullfile(root,'config','analysis.json')));
fatigue.validate_inputs(T,S);fatigue.validate_config(cfg);n=0;labels={};
for value=[Inf NaN 0 -1]
 b=S;b.main_D(1)=value;b.all_bolt_D(1)=max(b.main_D(1),b.side_D(1));reject(@()fatigue.validate_inputs(T,b));n=n+1;labels{end+1}=sprintf('spatial main %g',value);
 a=T;a.weld_D(1)=value;reject(@()fatigue.validate_inputs(a,S));n=n+1;labels{end+1}=sprintf('spectrum weld %g',value);
end
for value=[-0.1 1 1.1 Inf NaN]
 b=cfg;b.hypothetical_relative_perturbations=value;reject(@()fatigue.validate_config(b));n=n+1;labels{end+1}=sprintf('epsilon %g',value);
end
b=cfg;b.hypothetical_relative_perturbations=[.1 .1];reject(@()fatigue.validate_config(b));n=n+1;labels{end+1}='duplicate epsilon';
b=cfg;b.physical_memory_used_max_percent=86;reject(@()fatigue.validate_config(b));n=n+1;labels{end+1}='memory gate 86';
b=cfg;b.hypothetical_relative_perturbations=[0 .999];fatigue.validate_config(b);
fatigue.writejson(fullfile(root,'validation','review_rejection_tests.json'),struct('passed',true,'rejected_cases',n,'cases',{labels},'valid_zero_and_subunit_epsilon_accepted',true));fprintf('Rejected %d invalid contracts\n',n);
end
function reject(f)
failed=false;try,f();catch,failed=true;end;assert(failed,'Invalid case escaped rejection');
end
