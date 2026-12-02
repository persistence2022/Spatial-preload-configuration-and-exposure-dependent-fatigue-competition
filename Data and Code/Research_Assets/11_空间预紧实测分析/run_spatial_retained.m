function report=run_spatial_retained()
                                                                         
                                                                               
root=fileparts(mfilename('fullpath'));project=fileparts(root);
[status,raw]=system(sprintf('powershell -NoProfile -ExecutionPolicy Bypass -File "%s"',fullfile(project,'02_分析代码与数据','code','resource_gate.ps1')));
assert(status==0);gate=jsondecode(raw);assert(gate.physical_used_percent<=85);
T=readtable(fullfile(root,'spatial_retained_cut_fields.csv'),'TextType','string');
S=readtable(fullfile(root,'spatial_retained_summary.csv'),'TextType','string');
H=readtable(fullfile(root,'spatial_retained_sorted_distributions.csv'),'TextType','string');
assert(height(T)==192 && all(isfinite(T.SF1_N)) && all(T.SF1_N>0));
groups=["main","side"];checks=[];
for k=1:2
 a=T(T.group==groups(k) & T.orientation_deg==45,:);
 b=T(T.group==groups(k) & T.orientation_deg==225,:);
 assert(height(a)==height(b) && all(sort(a.command_N)==sort(b.command_N)));
 sa=sort(a.SF1_N);sb=sort(b.SF1_N);
 hh=H(H.group==groups(k),:);
 assert(isequal(sa,hh.SF1_45_N) && isequal(sb,hh.SF1_225_N));
 assert(isequal(sb-sa,hh.saved_delta_N));
 ss=S(S.group==groups(k),:);
 assert(abs(mean(a.SF1_N)-ss.retained_mean45_N)<=eps(ss.retained_mean45_N));
 assert(abs(mean(b.SF1_N)-ss.retained_mean225_N)<=eps(ss.retained_mean225_N));
                                                                                          
 delta=sum(b.SF1_N-a.SF1_N)/height(a);
 assert(abs(delta-ss.retained_mean_delta_N)<=eps(ss.retained_mean_delta_N));
 assert(max(abs(sb-sa))==ss.sorted_force_max_abs_delta_N);
 checks=[checks;struct('group',groups(k),'n',height(a),'mean_delta_N',delta,'max_sorted_abs_delta_N',max(abs(sb-sa)))]; %#ok<AGROW>
end
draw_spatial_retained_publication(root,T,S,H);
save(fullfile(root,'retained_preload_results.mat'),'T','S','H','checks');
report=struct('passed',true,'MATLAB_version',version,'source_rows',height(T),'comparisons',checks,'resource_gate',gate,'new_FE_jobs',0);
fid=fopen(fullfile(root,'MATLAB_actual_validation.json'),'w','n','UTF-8');fwrite(fid,jsonencode(report,'PrettyPrint',true),'char');fclose(fid);
disp(report);
end
function panel(ax,s)
ax.TickDir='out';box(ax,'off');grid(ax,'off');
v=ylim(ax);ylim(ax,[v(1)-.04*diff(v),v(2)+.14*diff(v)]);
text(ax,.015,.98,['(' s ')'],'Units','normalized','VerticalAlignment','top','FontSize',11,'FontWeight','bold','BackgroundColor','w','Margin',1);
end

