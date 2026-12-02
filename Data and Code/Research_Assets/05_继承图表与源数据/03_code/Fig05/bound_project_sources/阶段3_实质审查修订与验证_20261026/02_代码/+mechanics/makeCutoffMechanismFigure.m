function report=makeCutoffMechanismFigure(stageRoot)
                                                                     
                                                                       
if nargin<1,stageRoot=fileparts(fileparts(fileparts(mfilename('fullpath'))));end
source=fullfile(stageRoot,'04_结果','fixed_point_cutoff_activation','fixed_point_cutoff_activation.json');
transitions=fullfile(stageRoot,'04_结果','fixed_point_cutoff_activation','EC3_activation_transitions.csv');
sourceHash=fatigue.sha256(source);transitionHash=fatigue.sha256(transitions);
d=jsondecode(fileread(source));
assert(strcmp(d.status,'completed_verified_existing_memoryless_branch_postprocessing'));
assert(~d.new_FE&&~d.uses_damage_floor&&d.source_bins==1516);
T=readtable(transitions,TextType='string');
branch='descending';points={'baseline_main16','low_preload_main03'};retention=[1 .6 .3];
damage=zeros(3,2);increment=zeros(2,4);counts=zeros(2,4);
classes={'stays_active','zero_to_positive','positive_to_zero','stays_zero'};
for p=1:2
    for k=1:3
        q=d.fixed_point_totals(strcmp({d.fixed_point_totals.branch},branch)&...
            strcmp({d.fixed_point_totals.point_id},points{p})&[d.fixed_point_totals.retention]==retention(k));
        assert(isscalar(q));damage(k,p)=q.D_EC3;
    end
    q=d.activation_summary(strcmp({d.activation_summary.branch},branch)&...
        strcmp({d.activation_summary.point_id},points{p})&...
        [d.activation_summary.from_retention]==1&[d.activation_summary.to_retention]==.3);
    assert(isscalar(q));
    for k=1:4
        a=q.terms(strcmp({q.terms.activation_class},classes{k}));
        assert(isscalar(a));increment(p,k)=a.damage_change;counts(p,k)=a.bins;
    end
end
assert(all(sum(counts,2)==1516));
assert(max(abs(sum(increment,2)-(damage(3,:)-damage(1,:))'))<1e-18);
g=d.spatial_decomposition(strcmp({d.spatial_decomposition.branch},branch));assert(isscalar(g));
growth=[g.same_point_factor g.reselection_factor g.total_factor];
assert(abs(growth(1)*growth(2)-growth(3))<1e-12);
Q=T(T.branch==branch&T.point_id==points{2}&T.from_retention==1&T.to_retention==.3,:);
assert(height(Q)==1516);
cutoff=d.curve_parameters.EC3.delta_sigma_L_MPa;
assert(all((Q.old_excursion_MPa>=cutoff)==(Q.old_D_EC3>0)));
assert(all((Q.new_excursion_MPa>=cutoff)==(Q.new_D_EC3>0)));
assert(all(increment(:,3:4)==0,'all'));

out=fullfile(stageRoot,'05_图表','mechanics');if ~isfolder(out),mkdir(out);end
stem=fullfile(out,'Fig17_fixed_point_cutoff_mechanism');
blue=[0 .447 .698];orange=[.835 .369 0];grey=[.68 .68 .68];
fig=figure(Visible='off',Color='w',Units='centimeters',Position=[1 1 18 15.4],Renderer='painters');
guard=onCleanup(@()close(fig));lay=tiledlayout(fig,2,2,TileSpacing='compact',Padding='compact');

ax=nexttile(lay);b=bar(ax,1:3,damage*1e6,'grouped',BarWidth=.75);
b(1).FaceColor=blue;b(2).FaceColor=orange;set(b,'EdgeColor','none');
xticks(ax,1:3);xticklabels(ax,{'1.0','0.6','0.3'});
xlabel(ax,'Nominal preload retention');ylabel(ax,'Damage (\times10^{-6})');
title(ax,'(a) Fixed material points');ylim(ax,[0 20]);
legend(ax,{'{\it p}_0: main 16','{\it p}_1: main 03'},Location='northwest',Box='off',FontSize=8.5);
hold(ax,'on');plot(ax,b(2).XEndPoints(1:2),[0 0],'o',Color=orange,MarkerSize=4,LineWidth=1,HandleVisibility='off');
style(ax);

ax=nexttile(lay);hold(ax,'on');palette=[blue;grey;orange];
                                                                          
for k=1:3,bar(ax,k,growth(k),BarWidth=.66,FaceColor=palette(k,:),EdgeColor='none');end
xticks(ax,1:3);xticklabels(ax,{'Same point','Reselection','Envelope'});
ylabel(ax,'Damage ratio');title(ax,'(b) Growth and spatial selection');ylim(ax,[0 19]);
for k=1:3,text(ax,k,growth(k)+.45,sprintf('%.2f',growth(k)),HorizontalAlignment='center',FontName='Times New Roman',FontSize=9);end
xlabel(ax,'6.36 \times 2.36 \approx 15.00');style(ax);

ax=nexttile(lay);b=bar(ax,1:2,increment(:,1:2)*1e6,'stacked',BarWidth=.56);
b(1).FaceColor=blue;b(2).FaceColor=orange;set(b,'EdgeColor','none');
xticks(ax,1:2);xticklabels(ax,{'{\it p}_0: main 16','{\it p}_1: main 03'});
ylabel(ax,'Damage increase (\times10^{-6})');title(ax,'(c) Contributions across the cutoff');
ylim(ax,[0 22]);legend(ax,{'Persistently active bins','Newly active bins'},Location='northwest',Box='off',FontSize=8.5);
fraction=increment(1,2)/sum(increment(1,:));
text(ax,1,sum(increment(1,:))*1e6+.7,sprintf('13 activated bins\n%.1f%% of increase',fraction*100),...
    HorizontalAlignment='center',VerticalAlignment='bottom',FontName='Times New Roman',FontSize=8.5);
text(ax,2,sum(increment(2,:))*1e6+.5,'21 activated bins',HorizontalAlignment='center',...
    VerticalAlignment='bottom',FontName='Times New Roman',FontSize=8.5);
xlabel(ax,'Preload retention: 1.0 to 0.3');style(ax);

ax=nexttile(lay);hold(ax,'on');inactive=Q.activation_class=="stays_zero";
activated=Q.activation_class=="zero_to_positive";
assert(sum(inactive)==1495&&sum(activated)==21);
scatter(ax,Q.old_excursion_MPa(inactive),Q.new_excursion_MPa(inactive),9,[.74 .74 .74],'filled',DisplayName='Inactive');
scatter(ax,Q.old_excursion_MPa(activated),Q.new_excursion_MPa(activated),20,orange,'^','filled',DisplayName='Activated');
top=ceil(max([Q.old_excursion_MPa;Q.new_excursion_MPa;cutoff])*1.08);
plot(ax,[0 top],[0 top],':',Color=[.35 .35 .35],LineWidth=.7,HandleVisibility='off');
xline(ax,cutoff,'--',Color=[.2 .2 .2],LineWidth=.7,HandleVisibility='off');
yline(ax,cutoff,'--',Color=[.2 .2 .2],LineWidth=.7,HandleVisibility='off');
xlim(ax,[0 top]);ylim(ax,[0 top]);
xlabel(ax,'Stress excursion at {\it r} = 1 (MPa)');ylabel(ax,'Stress excursion at {\it r} = 0.3 (MPa)');
title(ax,'(d) Activation at the final control point');
legend(ax,Location='southeast',Box='off',FontSize=8.5);
text(ax,.40*top,.95*top,sprintf('Cutoff = %.2f MPa',cutoff),FontName='Times New Roman',FontSize=8.5,VerticalAlignment='top');
style(ax);

set(fig,PaperUnits='centimeters',PaperSize=[18 15.4],PaperPosition=[0 0 18 15.4]);
savefig(fig,[stem '.fig']);print(fig,[stem '.pdf'],'-dpdf','-vector');
print(fig,[stem '.svg'],'-dsvg','-vector');print(fig,[stem '.png'],'-dpng','-r200');
save([stem '_data.mat'],'damage','increment','counts','growth','retention','Q','cutoff','fraction');
assert(strcmp(sourceHash,fatigue.sha256(source))&&strcmp(transitionHash,fatigue.sha256(transitions)),...
    'mechanics:SourceChanged','Cutoff figure sources changed during export.');
report=struct('status','executed_native_MATLAB_figure_pending_visual_review','actual_runtime',version,...
    'source_sha256',sourceHash,'transitions_sha256',transitionHash,'code_sha256',fatigue.sha256([mfilename('fullpath') '.m']),...
    'branch',branch,'retention',retention,'damage',damage,'damage_increment_by_class',increment,...
    'activation_classes',{classes},'bin_counts_by_class',counts,'growth_factors',growth,...
    'newly_active_share_of_frozen_point_increment',fraction,'common_bin_count',1516,...
    'caption',['Fixed-point growth, spatial reselection and cutoff participation for the archived My spectrum mapped onto the descending calibrated response branch. ',...
    'The same 1516 nonzero bins and their archived counts are used at each independently assembled preload state. ',...
    '(a) EC3 damage at p_0 = main16, element160, IP1, -5 degrees and p_1 = main03, element30, IP1, -180 degrees. Zero values are plotted exactly. ',...
    '(b) The main-group growth ratio equals growth at the original control point times the final-state spatial-reselection ratio; the factors have their stated distinct denominators. ',...
    '(c) Changes from r=1 to 0.3 are partitioned by whether each bin already contributed damage or became active under the specified cutoff. ',...
    'No bin becomes inactive in these two point comparisons; the 1493 and 1495 persistently inactive bins contribute zero damage change. ',...
    '(d) Full stress excursions for all 1516 bins at p_1; dashed lines show the EC3 range cutoff and the dotted line shows equal excursions. ',...
    sprintf('The diameter-adjusted cutoff is %.8g MPa, and equality is evaluated on the m=5 branch. ',cutoff),...
    'The fixed-point stress histories are piecewise-linear mappings of saved load-step endpoints with their declared branch history. ',...
    'These panels distinguish the specified S-N mapping and spatial envelope from the mechanical causes of stress-range change.']);
fid=fopen([stem '_caption_and_evidence.json'],'w','n','UTF-8');g=onCleanup(@()fclose(fid));
fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
fprintf('FIG17_CUTOFF_MECHANISM_EXPORTED\n');
end
function style(ax)
set(ax,FontName='Times New Roman',FontSize=9,LineWidth=.7,TickDir='out',Box='off');
ax.Title.FontSize=9.5;ax.Title.FontWeight='normal';
ax.XLabel.FontName='Times New Roman';ax.YLabel.FontName='Times New Roman';
end
