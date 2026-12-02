function report=render_spectrum_concentration()
                                                                         
root=fileparts(mfilename('fullpath'));oldPath=path;cleanup=onCleanup(@()path(oldPath));addpath(fullfile(fileparts(root),'02_分析代码与数据','code'));out=fullfile(root,'figures');if ~exist(out,'dir'),mkdir(out);end
T=readtable(fullfile(root,'group_concentration.csv'),'TextType','string');B=readtable(fullfile(root,'bin_damage_allocations.csv'),'TextType','string');C=readtable(fullfile(root,'concentration_curves.csv'));P=readtable(fullfile(root,'population_allocation_overlap.csv'),'TextType','string');
assert(height(T)==48 && height(B)==48*1516 && height(P)==36);
co=[0 89 163;97 110 117;5 117 92;5 117 92]/255;cm=parula(128);
labels={'M EC3','M F1','M W3','S EC3','S F1','S W3','W normal','W search'};
cols={'1 A','1 D','0.6 A','0.6 D','0.3 A','0.3 D'};
Z=zeros(8,6);Q=Z;
for j=1:height(T)
 row=groupRow(T.population(j),T.scenario(j));col=find([1 .6 .3]==T.r(j))*2-(T.branch(j)=="ascending");
 Z(row,col)=T.bins_for_90_percent(j);Q(row,col)=T.source_share_of_top_damage90_bins(j);
end
f=canvas(183,153);ax=axes(f,'Position',[.105 .595 .335 .32]);hold(ax,'on');
E=B(B.group_id==1,:);[~,ii]=sort(E.source_count,'descend');scatter(ax,-E.mean_Fx_kN/200,E.range_Fx_kN/200,5,log10(E.source_share*100),'s','filled');
scatter(ax,-E.mean_Fx_kN(ii(1:16))/200,E.range_Fx_kN(ii(1:16))/200,14,'k','o','LineWidth',.65);
xlabel(ax,'Mean load coordinate {\it q}');ylabel(ax,'Range of load coordinate {\it q}');clim(ax,[-8.5 1.2]);colormap(ax,cm);panel(ax,'a');vbar(f,[.465 .595 .016 .32],[-8.5 1.2],cm,'log_{10} count share (%)');
ax=axes(f,'Position',[.64 .595 .335 .32]);hold(ax,'on');
for j=1:height(T)
 r=C(C.group_id==j,:);g=popIndex(T.population(j));ls='-';if T.branch(j)=="descending",ls='--';end
 plot(ax,r.rank,r.damage_cumulative_own_rank*100,'Color',co(g,:),'LineStyle',ls,'LineWidth',.85,'HandleVisibility','off');
end
r=C(C.group_id==1,:);plot(ax,r.rank,r.source_count_cumulative*100,'k:','LineWidth',1.25,'HandleVisibility','off');
for g=1:3,plot(ax,nan,nan,'Color',co(g,:),'LineWidth',1.25);end
plot(ax,nan,nan,'k:','LineWidth',1.25);set(ax,'XScale','log','XLim',[1 1516],'YLim',[0 101]);xlabel(ax,'Rank within each allocation');ylabel(ax,'Cumulative share (%)');
lg=legend(ax,{'Main','Side','Weld','Counts'},'NumColumns',2,'Box','off','FontSize',8);lg.Units='normalized';lg.Position=[.67 .935 .30 .06];panel(ax,'b');
ax=axes(f,'Position',[.105 .12 .335 .315]);matrix(ax,Z,[0 270],cm);set(ax,'XTick',1:6,'XTickLabel',cols,'YTick',1:8,'YTickLabel',labels,'TickLength',[0 0]);xlabel(ax,'Preload ratio and branch');panel(ax,'c');vbar(f,[.465 .12 .016 .315],[0 270],cm,'Cells carrying 90% of damage');
for rr=1:8,for cc=1:6,text(ax,cc,rr,sprintf('%d',Z(rr,cc)),'HorizontalAlignment','center','FontSize',8,'Color',ternary(Z(rr,cc)<120,[1 1 1],[0 0 0]));end,end
ax=axes(f,'Position',[.64 .12 .245 .315]);matrix(ax,log10(Q*100),[-5.2 .3],cm);set(ax,'XTick',1:6,'XTickLabel',cols,'YTick',1:8,'YTickLabel',labels,'TickLength',[0 0]);xlabel(ax,'Preload ratio and branch');xtickangle(ax,35);panel(ax,'d');vbar(f,[.905 .12 .016 .315],[-5.2 .3],cm,'log_{10} associated count share (%)');
writeFigure(f,out,'F36_exposure_damage_concentration');
f=canvas(183,156);xpos=[.085 .405 .725];w=.235;example=["main","side","weld_normal"];
E=cell(1,3);for g=1:3
 sel=T.job=="kk_r030" & T.branch=="descending" & T.population==example(g);if g<3,sel=sel&T.scenario=="W3";end
 E{g}=B(B.group_id==T.group_id(sel),:);
end
pair=[1 3;2 3;1 2];pairLabels={'Main minus weld','Side minus weld','Main minus side'};
dv=zeros(1516,3);for g=1:3,dv(:,g)=100*(E{pair(g,1)}.damage_share-E{pair(g,2)}.damage_share);end
lim=max(abs(dv),[],'all');scale=1e-4;zlim=asinh(lim/scale);dc=interp1([0 .5 1],[0 89 163;245 245 245;209 87 20]/255,linspace(0,1,128));
for g=1:3
 ax=axes(f,'Position',[xpos(g) .60 w .275]);hold(ax,'on');e=E{1};nz=dv(:,g)~=0;
 scatter(ax,-e.mean_Fx_kN(~nz)/200,e.range_Fx_kN(~nz)/200,3,[.86 .87 .88],'s','filled');scatter(ax,-e.mean_Fx_kN(nz)/200,e.range_Fx_kN(nz)/200,5,asinh(dv(nz,g)/scale),'s','filled');
 clim(ax,[-zlim zlim]);colormap(ax,dc);xlabel(ax,'Mean load coordinate {\it q}');if g==1,ylabel(ax,'Range of load coordinate {\it q}');end
 panel(ax,char('a'+g-1));text(ax,.98,.93,pairLabels{g},'Units','normalized','HorizontalAlignment','right','FontSize',8);
end
a=hbar(f,[.24 .965 .55 .012],[-zlim zlim],dc,'Difference in damage share (percentage points)');ticks=[-1 -.01 0 .01 1];set(a,'XTick',asinh(ticks/scale),'XTickLabel',{'−1','−0.01','0','0.01','1'});
for mode=1:3
 if mode<3,z=zeros(6,6);else,z=zeros(3,6);end
 for j=1:height(P)
  col=find([1 .6 .3]==P.r(j))*2-(P.branch(j)=="ascending");cr=find(["EC3","F1","W3"]==P.scenario(j));wr=1+(P.weld_definition(j)=="weld95");
  if mode==1,z((wr-1)*3+cr,col)=P.main_to_weld_TV(j);elseif mode==2,z((wr-1)*3+cr,col)=P.side_to_weld_TV(j);else,z(cr,col)=P.main_to_side_TV(j);end
 end
 ax=axes(f,'Position',[xpos(mode) .13 w .305]);matrix(ax,z,[0 1],cm);
 if mode<3,yl={'EC3 N','F1 N','W3 N','EC3 S','F1 S','W3 S'};else,yl={'EC3','F1','W3'};end
 set(ax,'XTick',1:6,'XTickLabel',cols,'YTick',1:size(z,1),'YTickLabel',yl,'TickLength',[0 0]);xtickangle(ax,45);xlabel(ax,'Preload ratio and branch');panel(ax,char('d'+mode-1));
                                                                             
end
hbar(f,[.32 .515 .38 .012],[0 1],cm,'Total variation distance');
writeFigure(f,out,'F37_population_spectrum_overlap');
report=struct('passed',true,'MATLAB',version,'figures',2,'fixed_point_allocations',48,'paired_conditions',36,'width_mm',183,'new_FE_jobs',0);
fid=fopen(fullfile(root,'MATLAB_actual_render.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));fclose(fid);
end
function i=groupRow(p,s)
if p=="main",i=find(["EC3","F1","W3"]==s);elseif p=="side",i=3+find(["EC3","F1","W3"]==s);elseif p=="weld_normal",i=7;else,i=8;end
end
function i=popIndex(p)
i=find(["main","side","weld_normal","weld95"]==p);
end
function y=ternary(c,a,b)
if c,y=a;else,y=b;end
end
function f=canvas(w,h)
f=figure('Visible','off','Color','w','Units','centimeters','Position',[1 1 w/10 h/10],'PaperUnits','centimeters','PaperPosition',[0 0 w/10 h/10],'PaperSize',[w/10 h/10],'Renderer','painters');
set(f,'DefaultAxesFontName','Times New Roman','DefaultAxesFontSize',8,'DefaultAxesLabelFontSizeMultiplier',1,'DefaultAxesTitleFontSizeMultiplier',1,'DefaultAxesLineWidth',.65,'DefaultTextFontName','Times New Roman','DefaultTextFontSize',8,'DefaultLineLineWidth',1.25);
end
function panel(ax,label)
set(ax,'Box','off','FontName','Times New Roman','FontSize',8,'LineWidth',.65,'Layer','top');text(ax,-.19,1.10,['(' label ')'],'Units','normalized','FontSize',9,'FontWeight','bold','Clipping','off');
end
function matrix(ax,z,lim,cm)
hold(ax,'on');for rr=1:size(z,1),for cc=1:size(z,2),idx=max(1,min(size(cm,1),1+floor((z(rr,cc)-lim(1))/diff(lim)*(size(cm,1)-1))));patch(ax,cc+[-.5 .5 .5 -.5],rr+[-.5 -.5 .5 .5],cm(idx,:),'EdgeColor','none');end,end
set(ax,'XLim',[.5 size(z,2)+.5],'YLim',[.5 size(z,1)+.5],'YDir','reverse');
end
function vbar(f,pos,lim,cm,label)
a=axes(f,'Position',pos,'FontName','Times New Roman','FontSize',8,'LabelFontSizeMultiplier',1);hold(a,'on');y=linspace(lim(1),lim(2),size(cm,1)+1);for k=1:size(cm,1),patch(a,[0 1 1 0],y([k k k+1 k+1]),cm(k,:),'EdgeColor',cm(k,:),'LineWidth',.05);end
set(a,'XLim',[0 1],'YLim',lim,'XTick',[],'YAxisLocation','right','Box','on','TickLength',[0 0]);ylabel(a,label);
end
function a=hbar(f,pos,lim,cm,label)
a=axes(f,'Position',pos,'FontName','Times New Roman','FontSize',8,'LabelFontSizeMultiplier',1);hold(a,'on');x=linspace(lim(1),lim(2),size(cm,1)+1);for k=1:size(cm,1),patch(a,x([k k+1 k+1 k]),[0 0 1 1],cm(k,:),'EdgeColor',cm(k,:),'LineWidth',.05);end
set(a,'XLim',lim,'YLim',[0 1],'YTick',[],'Box','on','TickLength',[0 0],'XTick',[lim(1) mean(lim) lim(2)]);xlabel(a,label);
end
function writeFigure(f,out,name)
fatigue.export_figure(f,out,name);close(f);
end
