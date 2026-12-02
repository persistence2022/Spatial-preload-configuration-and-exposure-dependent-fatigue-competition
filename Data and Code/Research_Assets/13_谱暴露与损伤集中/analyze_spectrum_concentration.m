function report=analyze_spectrum_concentration(root)
                                                                         
                                                                              
if nargin<1,root=fileparts(mfilename('fullpath'));end
project=fileparts(root);addpath(fullfile(project,'02_分析代码与数据','code'));
t0=tic;
[status,raw]=system(sprintf('powershell -NoProfile -ExecutionPolicy Bypass -File "%s"',fullfile(project,'02_分析代码与数据','code','resource_gate.ps1')));
assert(status==0);memory=jsondecode(raw);assert(memory.physical_used_percent<=85);
source=fullfile(project,'03_来源与材料点包络','fixed_controller_kernels_1516.csv');
axisfile=fullfile(root,'verified_dimensionless_bin_axes.csv');
identity=jsondecode(fileread(fullfile(root,'frozen_input_identity.json')));
assert(strcmp(fatigue.sha256(source),identity.kernel_sha256));
assert(strcmp(fatigue.sha256(axisfile),identity.axes_sha256));
frozen={'group_concentration.csv','bin_damage_allocations.csv','concentration_curves.csv','population_allocation_overlap.csv'};
before=cellfun(@(x)fatigue.sha256(fullfile(root,x)),frozen,'UniformOutput',false);
K=readtable(source,'TextType','string','VariableNamingRule','preserve');
K=K(K.control_selected_under=="source_counts",:);
assert(height(K)==48*1516);
AX=readtable(axisfile,'TextType','string','VariableNamingRule','preserve');
AX=sortrows(AX,{'source_row','source_column'});
assert(height(AX)==1516 && height(unique(AX(:,{'source_row','source_column'}),'rows'))==1516);
cells=[AX.source_row AX.source_column];n=AX.source_count_word;
assert(all(isfinite(n)&n>0));W=csum(n);p=n/W;
[~,sourceRank]=sortrows([-n,cells],[1 2 3]);
sourceNeff=1/csum(p.^2);sourceTop16=csum(p(sourceRank(1:16)));
ref=readtable(fullfile(root,'group_concentration.csv'),'TextType','string','VariableNamingRule','preserve');assert(height(ref)==48);
metrics=table;allocations=table;curves=table;
lookup=containers.Map('KeyType','char','ValueType','any');
metricNames={'bins','positive_damage_bins','total_damage','source_count_total','source_effective_bins','damage_effective_bins','bins_for_50_percent','bins_for_90_percent','top16_source_count_share','top16_source_damage_share','top16_damage_share','source_to_damage_TV','damage_weighted_mean_Fx','damage_weighted_range_Fx','source_share_of_top_damage90_bins'};
maxMetricAbsolute=0;maxMetricRelative=0;integerChecks=0;
for j=1:height(ref)
 r=ref(j,:);z=K(K.job==r.job & K.branch==r.branch & K.population==r.population & K.scenario==r.scenario,:);
 z=sortrows(z,{'source_row','source_column'});
 assert(height(z)==1516 && isequal([z.source_row z.source_column],cells) && isequal(z.source_count,n));
 assert(numel(unique(z.point))==1 && z.point(1)==r.point);
 d=z.damage_per_closed_mapped_excursion;
 assert(all(isfinite(d)&d>=0));weighted=n.*d;D=csum(weighted);assert(D>0);
 q=weighted/D;lookup(makeKey(r.job,r.branch,r.population,r.scenario))=q;
 [~,damageRank]=sortrows([-q,cells],[1 2 3]);cq=cumsum(q(damageRank));n50=find(cq>=.5,1);n90=find(cq>=.9,1);
 fields=[1516,nnz(weighted>0),D,W,sourceNeff,1/csum(q.^2),n50,n90,sourceTop16,csum(q(sourceRank(1:16))),csum(q(damageRank(1:16))),.5*csum(abs(p-q)),csum(q.*AX.legacy_mean_Fx_kN_word),csum(q.*AX.legacy_range_Fx_kN_word),csum(p(damageRank(1:n90)))];
 row=table(j,r.job,r.r,r.branch,r.population,r.scenario,z.point(1),'VariableNames',{'group_id','job','r','branch','population','scenario','point'});
 for h=1:numel(metricNames)
  name=metricNames{h};row.(name)=fields(h);expected=r.(name);
  if ismember(name,{'bins','positive_damage_bins','bins_for_50_percent','bins_for_90_percent'}),assert(fields(h)==expected);integerChecks=integerChecks+1;
  elseif strcmp(name,'total_damage'),assert(abs(fields(h)-expected)<=2e-12*abs(expected));
  else,assert(abs(fields(h)-expected)<=max(2e-12,2e-12*abs(expected)));
  end
  maxMetricAbsolute=max(maxMetricAbsolute,abs(fields(h)-expected));
  if expected~=0,maxMetricRelative=max(maxMetricRelative,abs((fields(h)-expected)/expected));end
 end
 metrics=[metrics;row];
 gid=repmat(j,1516,1);
 al=table(gid,cells(:,1),cells(:,2),AX.legacy_mean_Fx_kN_word,AX.legacy_range_Fx_kN_word,n,d,weighted,p,q,'VariableNames',{'group_id','source_row','source_column','mean_Fx_kN','range_Fx_kN','source_count','unit_damage','weighted_damage','source_share','damage_share'});
 allocations=[allocations;al];
 cu=table(gid,(1:1516)',cumsum(p(sourceRank)),cumsum(q(sourceRank)),cq,'VariableNames',{'group_id','rank','source_count_cumulative','damage_cumulative_in_source_rank','damage_cumulative_own_rank'});
 curves=[curves;cu];
end
assert(lookup.Count==48);
pref=readtable(fullfile(root,'population_allocation_overlap.csv'),'TextType','string');
pairs=table;pairNames={'main_to_weld_TV','side_to_weld_TV','main_to_side_TV','main_weld_overlap','side_weld_overlap'};maxPairDifference=0;
for j=1:height(pref)
 r=pref(j,:);a=lookup(makeKey(r.job,r.branch,"main",r.scenario));b=lookup(makeKey(r.job,r.branch,"side",r.scenario));w=lookup(makeKey(r.job,r.branch,r.weld_definition,"D"));
 vals=[.5*csum(abs(a-w)),.5*csum(abs(b-w)),.5*csum(abs(a-b)),csum(min(a,w)),csum(min(b,w))];
 row=r(:,{'job','r','branch','scenario','weld_definition'});
 for h=1:numel(pairNames),name=pairNames{h};row.(name)=vals(h);diff=abs(vals(h)-r.(name));assert(diff<=2e-12);maxPairDifference=max(maxPairDifference,diff);end
 pairs=[pairs;row];
end
assert(height(pairs)==36);
                                                                      
                                                                  
aref=readtable(fullfile(root,'bin_damage_allocations.csv'),'TextType','string');aref=sortrows(aref,{'group_id','source_row','source_column'});
cref=readtable(fullfile(root,'concentration_curves.csv'),'TextType','string');cref=sortrows(cref,{'group_id','rank'});
assert(height(aref)==height(allocations) && height(cref)==height(curves));
allocationFields={'source_count','unit_damage','weighted_damage','source_share','damage_share'};maxAllocationRelative=0;
for j=1:numel(allocationFields)
 name=allocationFields{j};a=allocations.(name);b=aref.(name);assert(all((a==0)==(b==0)));rel=abs(a-b)./max(abs(b),realmin);assert(all(rel<=2e-12));maxAllocationRelative=max(maxAllocationRelative,max(rel));
end
maxCurveDifference=0;
for name=["source_count_cumulative","damage_cumulative_in_source_rank","damage_cumulative_own_rank"]
 diff=abs(curves.(name)-cref.(name));assert(all(diff<=2e-12));maxCurveDifference=max(maxCurveDifference,max(diff));
end
fatigue.writecsvfull(metrics,fullfile(root,'MATLAB_group_concentration.csv'));
fatigue.writecsvfull(allocations,fullfile(root,'MATLAB_bin_damage_allocations.csv'));
fatigue.writecsvfull(curves,fullfile(root,'MATLAB_concentration_curves.csv'));
fatigue.writecsvfull(pairs,fullfile(root,'MATLAB_population_allocation_overlap.csv'));
after=cellfun(@(x)fatigue.sha256(fullfile(root,x)),frozen,'UniformOutput',false);assert(isequal(before,after));
report=struct('passed',true,'MATLAB_version',version,'MATLAB_release',version('-release'),'wall_seconds',toc(t0),'resource_gate',memory,'source_sha256',identity.kernel_sha256,'axes_sha256',identity.axes_sha256,'analysis_source_sha256',fatigue.sha256(mfilename('fullpath')+".m"),'fixed_points',48,'bins_per_point',1516,'native_allocation_rows',height(allocations),'native_curve_rows',height(curves),'population_comparisons',height(pairs),'exact_integer_metric_checks',integerChecks,'max_metric_absolute_difference',maxMetricAbsolute,'max_metric_relative_difference',maxMetricRelative,'max_pair_absolute_difference',maxPairDifference,'max_allocation_relative_difference',maxAllocationRelative,'max_cumulative_absolute_difference',maxCurveDifference,'comparison_limit',2e-12,'frozen_csv_unchanged',true,'frozen_csv_names',{frozen},'frozen_csv_sha256',{before},'new_FE_jobs',0,'scope','Native MATLAB numerical reproduction from 48 source-count-selected fixed-material-point kernels. Bin effective counts are concentration indices, not independent sample counts. TV compares normalized damage allocation. Legacy Fx axis columns retain original labels only. No annualization or physical validation is inferred.','tolerance_scope','Independent floating-point implementation comparison, not an FE or physical error bound.');
fatigue.writejson(fullfile(root,'MATLAB_analysis_verified.json'),report);disp(report);
end

function y=csum(x)
                                                                      
y=0;c=0;for i=1:numel(x),t=x(i)-c;u=y+t;c=(u-y)-t;y=u;end
end
function k=makeKey(job,branch,population,scenario)
k=char(strjoin([string(job),string(branch),string(population),string(scenario)],"|"));
end
