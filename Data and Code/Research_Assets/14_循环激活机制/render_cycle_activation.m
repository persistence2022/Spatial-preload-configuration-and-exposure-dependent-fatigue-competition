function report=render_cycle_activation()
                                                                           
root=fileparts(mfilename('fullpath'));oldPath=path;cleanup=onCleanup(@()path(oldPath));addpath(fullfile(fileparts(root),'02_分析代码与数据','code'));out=fullfile(root,'figures');if ~exist(out,'dir'),mkdir(out);end
opts=detectImportOptions(fullfile(root,'selected_material_point_activation.csv'),'TextType','string');opts=setvartype(opts,{'damage_category','comparison','family','bolt_id'},'string');
P=readtable(fullfile(root,'selected_material_point_activation.csv'),opts);C=readtable(fullfile(root,'uniquely_paired_cycle_activation.csv'),'TextType','string');
assert(height(P)==11635 && height(C)==23270 && all(C.Count==.5));
G=readtable(fullfile(root,'main_bolt_azimuth.csv'),'TextType','string');G=sortrows(G,'initial_azimuth_deg');assert(height(G)==24);
f=figure('Visible','off','Color','w','Units','centimeters','Position',[1 1 18.3 18.3],'PaperUnits','centimeters','PaperPosition',[0 0 18.3 18.3],'PaperSize',[18.3 18.3],'Renderer','painters');
set(f,'DefaultAxesFontName','Times New Roman','DefaultAxesFontSize',8,'DefaultAxesLabelFontSizeMultiplier',1,'DefaultAxesTitleFontSizeMultiplier',1,'DefaultAxesLineWidth',.65,'DefaultTextFontName','Times New Roman','DefaultTextFontSize',8,'DefaultLineLineWidth',1.25);
co=[0 89 163;97 110 117]/255;cases=["spatial000","spatial180"];phases=[45 225];
for j=1:2
 ax=axes(f,'Position',[.105+(j-1)*.50 .665 .35 .26]);hold(ax,'on');
 for g=1:2
  fam=["main","side"];q=C(C.comparison==cases(j)&C.family==fam(g),:);
  x=q.baseline_signed_margin_MPa./q.baseline_cutoff_MPa;y=q.spatial_signed_margin_MPa./q.spatial_cutoff_MPa;
  marks={'o','s'};scatter(ax,x,y,4,co(g,:),marks{g},'LineWidth',.45);
 end
 xline(ax,0,'k:','LineWidth',.65);yline(ax,0,'k:','LineWidth',.65);
 xlabel(ax,'Uniform-state normalized cutoff margin');ylabel(ax,'Spatial-state normalized cutoff margin');panel(ax,char('a'+j-1));
 text(ax,.97,1.04,sprintf('Weak-sector centre %d°',phases(j)),'Units','normalized','HorizontalAlignment','right','FontSize',8);
end
lg=legend(ax,{'Main bolts','Side bolts'},'Orientation','horizontal','Box','off','FontSize',8);lg.Units='normalized';lg.Position=[.48 .965 .40 .025];
Z=zeros(24,4);for j=1:2,for k=1:24
 q=P(P.comparison==cases(j)&P.family=="main"&P.bolt_id==G.bolt_id(k),:);Z(k,2*j-1)=sum(q.damage_category=="0+");Z(k,2*j)=sum(q.damage_category=="+0");
end,end
ax=axes(f,'Position',[.105 .095 .35 .445]);hold(ax,'on');cm=parula(128);lim=max(Z,[],'all');
for r=1:24,for c=1:4
 idx=1+floor(Z(r,c)/lim*127);patch(ax,c+[-.5 .5 .5 -.5],r+[-.5 -.5 .5 .5],cm(idx,:),'EdgeColor','none');
 text(ax,c,r,sprintf('%d',Z(r,c)),'FontSize',8,'HorizontalAlignment','center','Color',colorFor(Z(r,c)/lim));
end,end
set(ax,'YDir','reverse','XLim',[.5 4.5],'YLim',[.5 24.5],'XTick',1:4,'XTickLabel',{'45° on','45° off','225° on','225° off'},'YTick',1:24,'YTickLabel',replace(G.bolt_id,'main_',''),'TickLength',[0 0]);
ylabel(ax,'Main-bolt ID in increasing azimuth');xlabel(ax,'Spatial arrangement and EC3 activation');panel(ax,'c');
ax=axes(f,'Position',[.63 .20 .33 .34]);hold(ax,'on');handles=gobjects(4,1);labs=cell(4,1);n=0;
for j=1:2,for g=1:2
 fam=["main","side"];q=P(P.comparison==cases(j)&P.family==fam(g),:);v=min(q.min_abs_cutoff_margin0_MPa,q.min_abs_cutoff_margin1_MPa);v=sort(v);assert(all(v>0));n=n+1;
 ls='-';if j==2,ls='--';end;handles(n)=stairs(ax,v,(1:numel(v))/numel(v),'Color',co(g,:),'LineStyle',ls,'LineWidth',1.25);labs{n}=sprintf('%s, %d°',fam(g),phases(j));
end,end
set(ax,'XScale','log','YLim',[0 1]);xlabel(ax,'Nearest absolute cutoff margin (MPa)');ylabel(ax,'Fraction of selected material points');panel(ax,'d');
lg=legend(ax,handles,labs,'Box','off','NumColumns',2,'FontSize',8);lg.Units='normalized';lg.Position=[.61 .085 .36 .065];
name='F38_endpoint_matched_cutoff_activation';fatigue.export_figure(f,out,name);close(f);
report=struct('passed',true,'MATLAB',version,'selected_material_points',height(P),'paired_half_cycle_records',height(C),'all_Count_half',true,'new_FE_jobs',0,'width_mm',183,'height_mm',183,'source_scope','Selected EC3 activation changes, not all points or independent specimens');
fid=fopen(fullfile(root,'MATLAB_actual_render.json'),'w','n','UTF-8');fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));fclose(fid);
end
function panel(a,s),set(a,'Box','off','FontName','Times New Roman','FontSize',8,'LineWidth',.65,'Layer','top');text(a,-.18,1.09,['(' s ')'],'Units','normalized','FontSize',9,'FontWeight','bold','Clipping','off');end
function c=colorFor(v),c=[1 1 1];if v>.45,c=[0 0 0];end,end
