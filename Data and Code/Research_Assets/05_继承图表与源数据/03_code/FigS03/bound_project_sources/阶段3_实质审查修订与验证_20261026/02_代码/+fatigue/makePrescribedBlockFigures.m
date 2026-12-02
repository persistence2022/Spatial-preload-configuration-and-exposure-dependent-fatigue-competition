function report = makePrescribedBlockFigures(stageRoot)
                                                                               
base=fullfile(stageRoot,'04_结果','prescribed_blocks');out=fullfile(stageRoot,'05_图表','fatigue');if ~isfolder(out),mkdir(out);end
jobs={'kk_r100_service','kk_r060','kk_r030'};
registeredPath=fullfile(base,'all96_registered13_comparison.json');weldLabel='Named weld stations (30)';weldScope='30 fixed stations on TC1-18 and TC2-18';
if isfile(registeredPath)
    saved=jsondecode(fileread(registeredPath));jobs=cellstr(string({saved.sources.output_id}));
    comparison=fatigue.compareRegisteredWeldBlocks(stageRoot,struct('output_ids',{jobs}));
    T=readtable(fullfile(base,'all96_registered13_comparison.csv'),'TextType','string');
    coverage=comparison.coverage;
    weldLabel=sprintf('Weld direction scenario (%d)',coverage.weld_station_count);
    weldScope=sprintf('%d fixed material stations at %d registered weld locations, with native local thickness and explicit sampling eligibility',coverage.weld_station_count,coverage.weld_hotspot_count);
else
    fatigue.compareAllBoltBlocks(stageRoot);T=readtable(fullfile(base,'all96_block_comparison.csv'),'TextType','string');
end
E=T(T.scenario=="EC3",:);r=E.retention_ratio;hasNormal=ismember('toe_normal_weld_D',T.Properties.VariableNames);
font='Times New Roman';blue=[.02 .32 .55];purple=[.53 .30 .68];orange=[.84 .36 .08];black=[.15 .15 .15];colors=[blue;purple;orange];
f=figure('Visible','off','Color','w','Units','centimeters','Position',[2 2 21 8.6]);g=onCleanup(@()closeValid(f));tl=tiledlayout(f,1,3,'TileSpacing','compact','Padding','compact');
ax=nexttile(tl);hold(ax,'on');semilogy(ax,r,E.main_D,'-o','Color',blue,'LineWidth',1.3,'MarkerSize',4);semilogy(ax,r,E.side_D,'-s','Color',purple,'LineWidth',1.3,'MarkerSize',4);semilogy(ax,r,E.named_weld_D,'-^','Color',orange,'LineWidth',1.3,'MarkerSize',4);semilogy(ax,r,E.all96_D,'--','Color',black,'LineWidth',1.2);set(ax,'YScale','log');ylabel(ax,'Damage per prescribed block');title(ax,'(a) Competing populations');legend(ax,{'Main bolts (24)','Side bolts (72)',weldLabel,'All-bolt envelope'},'Location','northwest','Box','off','FontSize',7.5);ylim(ax,[1e-8 1e-3]);
if hasNormal
    semilogy(ax,r,E.toe_normal_weld_D,':d','Color',[.2 .5 .3],'LineWidth',1.2,'MarkerSize',4);
    legend(ax,{'Main bolts (24)','Side bolts (72)',weldLabel,'All-bolt envelope','Weld toe-normal'},'Location','northwest','Box','off','FontSize',7);
end
values=[E.main_D;E.side_D;E.named_weld_D];positive=values(values>0);ylim(ax,[10^floor(log10(min(positive))),10^(ceil(log10(max(positive)))+.5)]);
ax=nexttile(tl);hold(ax,'on');semilogy(ax,r,E.main_relative,'-o','Color',blue,'LineWidth',1.3,'MarkerSize',4);semilogy(ax,r,E.all96_relative,'-s','Color',black,'LineWidth',1.3,'MarkerSize',4);semilogy(ax,r,E.weld_relative,'-^','Color',orange,'LineWidth',1.3,'MarkerSize',4);set(ax,'YScale','log');ylabel(ax,'Damage / damage at r = 1');title(ax,'(b) Differential damage growth');legend(ax,{'Main bolts','All 96 bolts','Named welds'},'Location','northwest','Box','off','FontSize',7.5);
if hasNormal
    semilogy(ax,r,E.toe_normal_weld_D/E.toe_normal_weld_D(r==1),':d','Color',[.2 .5 .3],'LineWidth',1.2,'MarkerSize',4);
    legend(ax,{'Main bolts','All 96 bolts','Weld direction scenario','Weld toe-normal'},'Location','northwest','Box','off','FontSize',7);
end
lim=ylim(ax);ylim(ax,[.99 lim(2)]);
text(ax,.06,.31,sprintf('All bolts at r = 0.6: %.4f',E.all96_relative(r==.6)),...
    'Units','normalized','FontName',font,'FontSize',7,'VerticalAlignment','top');
ax=nexttile(tl);hold(ax,'on');scenario={'EC3','F1','W3'};for k=1:3,ix=T.scenario==string(scenario{k});plot(ax,T.retention_ratio(ix),T.C_all96(ix),'-o','Color',colors(k,:),'LineWidth',1.3,'MarkerSize',4);end;yline(ax,0,':','Color',black,'LineWidth',1);ylabel(ax,'C = ln(D_{all bolts}/D_{named welds})');title(ax,'(c) Resistance-conditioned ranking');legend(ax,{'EC3','DNV F1','DNV W3'},'Location','northwest','Box','off','FontSize',7.5);
if hasNormal
    for k=1:3,ix=T.scenario==string(scenario{k});plot(ax,T.retention_ratio(ix),T.C_all96_toe_normal(ix),'--s','Color',colors(k,:),'LineWidth',1.1,'MarkerSize',3,'HandleVisibility','off');end
    text(ax,.08,.72,{'Solid: direction scenario','Dashed: toe-normal'},'Units','normalized','FontName',font,'FontSize',7,'VerticalAlignment','top');
end
axesList=findall(f,'Type','axes');for k=1:numel(axesList),formatAxes(axesList(k),font);set(axesList(k),'XDir','reverse','XLim',[.25 1.05],'XTick',[.3 .6 1]);xlabel(axesList(k),'Main-bolt preload retention, r');end
export(f,out,'Fig07_prescribed_block_competition',[21 8.6]);close(f);clear g
writetable(T,fullfile(out,'Fig07_prescribed_block_data.csv'));

mapping=readtable(fullfile(stageRoot,'03_计算与缓存','abaqus','bolt_mapping_96.csv'),'TextType','string');perBolt=table;
for k=1:3
    for group=["main","side"]
        t=readtable(fullfile(base,jobs{k},['all96_' char(group) '_fixed_point_damage.csv']),'TextType','string');ids=unique(t.bolt_id,'stable');
        for j=1:numel(ids)
            ix=find(t.bolt_id==ids(j));[D,index]=max(t.D_EC3(ix));v=t(ix(index),:);m=mapping(mapping.bolt_id==ids(j),:);assert(height(m)==1);
            row=table(string(jobs{k}),r(k),group,ids(j),m.index,m.cx,m.cy,m.cz,atan2d(m.cy,m.cx),D,v.angle_deg,v.element,...
                'VariableNames',{'job','retention_ratio','population','bolt_id','bolt_index','cx_mm','cy_mm','cz_mm','azimuth_deg','damage_EC3','material_angle_deg','element'});perBolt=[perBolt;row]; %#ok<AGROW>
        end
    end
end
writetable(perBolt,fullfile(out,'Fig08_per_bolt_data.csv'));
f=figure('Visible','off','Color','w','Units','centimeters','Position',[2 2 21 15]);g=onCleanup(@()closeValid(f));tl=tiledlayout(f,2,2,'TileSpacing','compact','Padding','compact');
ax=nexttile(tl);hold(ax,'on');for k=1:3,t=sortrows(perBolt(perBolt.job==string(jobs{k})&perBolt.population=="main",:),'azimuth_deg');semilogy(ax,t.azimuth_deg,t.damage_EC3,'-o','Color',colors(k,:),'MarkerSize',3,'LineWidth',1);end;set(ax,'YScale','log');xlabel(ax,'Actual main-bolt azimuth (deg)');ylabel(ax,'Damage per prescribed block');title(ax,'(a) Main flange bolt distribution');legend(ax,{'r = 1.0','r = 0.6','r = 0.3'},'Location','northeast','Box','off','FontSize',8);
ax=nexttile(tl);hold(ax,'on');for k=1:3,t=sortrows(perBolt(perBolt.job==string(jobs{k})&perBolt.population=="side",:),'bolt_index');semilogy(ax,t.bolt_index,t.damage_EC3,'-o','Color',colors(k,:),'MarkerSize',2.5,'LineWidth',1);end;set(ax,'YScale','log');xlabel(ax,'Side-bolt identifier');ylabel(ax,'Damage per prescribed block');title(ax,'(b) Side connection bolt distribution');
record=jsondecode(fileread(fullfile(base,jobs{3},'all96_damage_result.json')));historyTable=table;
for k=1:2
    c=record.groups(k).controls(1);ax=nexttile(tl);hold(ax,'on');seq=(0:numel(c.stress_history_MPa)-1)';
    plot(ax,seq,c.stress_history_MPa,'-','Color',black,'LineWidth',1.35);plot(ax,seq,c.axial_history_MPa,'--','Color',blue,'LineWidth',1.2);plot(ax,seq,c.bending_history_MPa,':','Color',orange,'LineWidth',1.6);
    xlabel(ax,'Ordered state within the prescribed block');ylabel(ax,'Signed nominal stress (MPa)');
    if k==1,title(ax,'(c) Main-bolt control point, r = 0.3');else,title(ax,'(d) Side-bolt control point, r = 0.3');end
    legend(ax,{'Total','Axial','Bending'},'Location','best','Box','off','FontSize',8);xlim(ax,[0 numel(seq)-1]);
    h=table(repmat(string(record.groups(k).population),numel(seq),1),seq,c.stress_history_MPa,c.axial_history_MPa,c.bending_history_MPa,...
        'VariableNames',{'population','block_sequence','total_MPa','axial_MPa','bending_MPa'});historyTable=[historyTable;h]; %#ok<AGROW>
end
axesList=findall(f,'Type','axes');for k=1:numel(axesList),formatAxes(axesList(k),font);end
export(f,out,'Fig08_bolt_populations_and_components',[21 15]);close(f);clear g
writetable(historyTable,fullfile(out,'Fig08_control_components.csv'));
captions=struct;
captions.Fig07=['Conditional damage of the same prescribed +5 to -5 to +5 load block. (a) The 24 main-bolt and 72 side-bolt damage envelopes are evaluated at fixed material points; the all-bolt envelope is their maximum. The weld envelope covers ' weldScope '. (b) Relative changes distinguish main-bolt growth from the all-bolt envelope. (c) The all-bolt/weld index is shown under three complete bolt-resistance scenarios. EC3 side-bolt diameter is conditionally at most 30 mm (unit size factor); DNV side d = 27 mm and manufacturing categories are explicit scenarios. Weld stresses use actual 0.5t/1.5t tensor sampling and fixed material-direction D-characteristic comparison. The block is not annualized; end-state differences and residual half-cycles are retained. Lines connect assessed states and do not locate a transition threshold.'];
captions.Fig07=[captions.Fig07 ' The populated My spectrum has q support approximately [-4.957664884,3.695038622]; the +5 peak exceeds its positive endpoint. The observed ranking change in this symmetric calibration block is not evidence of a service-spectrum ranking change.'];
if hasNormal,captions.Fig07=[captions.Fig07 ' Green dotted diamonds in panels (a,b) give the fixed toe-normal D indicator. In panel (c), solid circles use the fixed-direction sector scenario and dashed squares use the fixed toe-normal indicator, at identical resistance and load-state definitions. Arbitrary directions sharing the D curve are a conditional scenario, not a DNV multiaxial certification.'];end
captions.Fig08='Spatially indexed bolt damage and fixed-point stress composition under the EC3 conditional scenario. (a) Main-bolt azimuth is computed from actual model center coordinates; each bolt value maximizes accumulated damage over its sections and fixed angles. (b) Side labels identify actual mapped bolts and are not a circumferential angle coordinate. Zero-damage points below the EC3 cutoff are absent on the logarithmic axis and remain in the data table. (c,d) At r=0.3, synchronous axial and bending stresses sum to the signed total at each fixed controlling material point. Separate ranges of axial and bending components are not added. The three snapshots retain main/side populations and do not assume that their control points coincide.';
sourceNote=' The three r cases are separately assembled and locked at their target preload. Responses in these figures use completed coarse load-step endpoints, separate from the ongoing original-control full-increment analysis.';
sourceNote=[sourceNote ' The common primary assessment uses the actually evaluated full-population 2.5-degree fixed-material grid; 5-degree results remain an angular sensitivity reference.'];
captions.Fig07=[captions.Fig07 sourceNote];captions.Fig08=[captions.Fig08 sourceNote];
captions.Fig07=[captions.Fig07 sprintf(' The all-bolt damage ratio at r = 0.6 is %.8f, a slight decrease of %.4f percent from r = 1; main-bolt growth does not imply monotonic growth of the all-bolt envelope.',E.all96_relative(r==.6),100*(1-E.all96_relative(r==.6)))];
report=struct('status','exported_pending_vector_and_visual_QA','matlab_version',version,'captions',captions,'scope','Actual complete finite prescribed blocks; no annual or calibrated life inference.');
report.source_output_ids=jobs;
if isfile(registeredPath),report.source_comparison_sha256=fatigue.sha256(registeredPath);report.coverage=coverage;end
save(fullfile(out,'prescribed_block_figure_data.mat'),'T','perBolt','historyTable','record','report');
fid=fopen(fullfile(out,'prescribed_block_figure_captions.json'),'w','n','UTF-8');g=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,'PrettyPrint',true));
end
function formatAxes(ax,font)
set(ax,'FontName',font,'FontSize',8.5,'TickDir','out','LineWidth',.7,'Box','off');ax.Title.FontName=font;ax.Title.FontSize=9.2;ax.Title.FontWeight='normal';ax.XLabel.FontName=font;ax.YLabel.FontName=font;
end
function export(f,out,stem,sz)
set(f,'PaperUnits','centimeters','PaperSize',sz,'PaperPosition',[0 0 sz],'InvertHardcopy','off');savefig(f,fullfile(out,[stem '.fig']));print(f,fullfile(out,[stem '.pdf']),'-dpdf','-vector');print(f,fullfile(out,[stem '.svg']),'-dsvg','-vector');print(f,fullfile(out,[stem '.png']),'-dpng','-r200');
end
function closeValid(f)
if isgraphics(f),close(f);end
end
