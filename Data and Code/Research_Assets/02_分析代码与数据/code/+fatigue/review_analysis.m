function review_analysis(R,root,drawFigures)
                                                                           
U=R.cases;out=fullfile(root,'results','formal');figout=fullfile(root,'figures');
models=["independent","main_only","side_only","weld_only","shared"];
epsgrid=[0 .01 .025 .05 .1 .2];E=table;N=table;caseData=U;
caseData.main_to_weld=log(U.main./U.weld);caseData.side_to_weld=log(U.side./U.weld);
caseData.controller=strings(height(U),1);caseData.three_group_margin=zeros(height(U),1);
for k=1:height(U)
 v=[U.main(k),U.side(k),U.weld(k)];[vv,ii]=sort(v,'descend');labels=["main","side","weld"];caseData.controller(k)=labels(ii(1));caseData.three_group_margin(k)=(vv(1)-vv(2))/(vv(1)+vv(2));
 for e=epsgrid
  for j=1:numel(models)
   m=models(j);ev=e*ones(1,3);if m=="main_only",ev=[e 0 0];elseif m=="side_only",ev=[0 e 0];elseif m=="weld_only",ev=[0 0 e];end
   lo=v.*(1-ev);hi=v.*(1+ev);
   if m=="shared",cl=U.C(k);ch=cl;possible=v==max(v);
   else,cl=log(max(lo(1:2))/hi(3));ch=log(max(hi(1:2))/lo(3));possible=false(1,3);for g=1:3,possible(g)=hi(g)>=max(lo(setdiff(1:3,g)));end,end
   ambiguous=cl<=0&&ch>=0;
   E=[E;table(k,m,e,cl,ch,ambiguous,possible(1),possible(2),possible(3),'VariableNames',{'case_index','model','epsilon','C_lower','C_upper','ambiguous','main_possible','side_possible','weld_possible'})]; %#ok<AGROW>
  end
 end
end
for e=epsgrid,for m=models,z=E(E.epsilon==e&E.model==m,:);N=[N;table(m,e,sum(z.ambiguous),sum(z.main_possible),sum(z.side_possible),sum(z.weld_possible),'VariableNames',{'model','epsilon','ambiguous','main_possible','side_possible','weld_possible'})];end,end %#ok<AGROW>
fatigue.writecsvfull(E,fullfile(out,'selective_group_perturbations.csv'));fatigue.writecsvfull(N,fullfile(out,'selective_group_counts.csv'));fatigue.writecsvfull(caseData,fullfile(out,'three_group_identity.csv'));
summary=struct('cases',height(U),'interval_rows',height(E),'shared_factor_category_changes',sum(E.ambiguous(E.model=="shared")),'maximum_margin_difference',max(abs(caseData.three_group_margin-U.margin)),'same_group_and_category_thresholds',all(abs(caseData.three_group_margin-U.margin)<1e-14),'perturbation_scope','Deterministic independent boxes or one shared multiplier, no probability model');fatigue.writejson(fullfile(out,'group_review_summary.json'),summary);
if ~drawFigures,return,end
set(groot,'defaultAxesFontName','Times New Roman','defaultTextFontName','Times New Roman','defaultAxesFontSize',10,'defaultTextFontSize',10,'defaultAxesLineWidth',.8,'defaultLineLineWidth',1.3,'defaultFigureColor','w');
blue=[0 89 163]/255;gray=[97 110 117]/255;green=[5 117 92]/255;orange=[209 87 20]/255;colors=[.15 .15 .15;blue;gray;green;orange];labels={'Independent','Main only','Side only','Weld only','Shared'};
[f,t]=newfig();ax=nexttile(t);hold(ax,'on');gc=[blue;gray;green];gn=["main","side","weld"];
for j=1:3,z=caseData(caseData.controller==gn(j),:);scatter(ax,z.main_to_weld,z.side_to_weld,26,gc(j,:),'filled');end;xline(ax,0,':','HandleVisibility','off');yline(ax,0,':','HandleVisibility','off');xlabel(ax,'Log main-to-weld ratio');ylabel(ax,'Log side-to-weld ratio');ylim(ax,[-4.1 .2]);legend(ax,{'Main bolts','Side bolts','Welds'},'Location','northoutside','NumColumns',3,'Box','off');panel(ax,'a');
ax=nexttile(t);hold(ax,'on');styles={'-o','-s','-^','-d','--'};for j=1:5,z=N(N.model==models(j),:);plot(ax,100*z.epsilon,z.ambiguous,styles{j},'Color',colors(j,:),'MarkerSize',4);end;xlabel(ax,'Assumed relative bound (%)');ylabel(ax,'Unresolved control entries');ylim(ax,[-1 48]);legend(ax,labels,'Location','northoutside','NumColumns',2,'Box','off');panel(ax,'b');
ax=nexttile(t);hold(ax,'on');[~,ix]=sort(abs(U.C));ix=ix(1:12);for j=1:4,for q=1:numel(ix),z=E(E.case_index==ix(q)&E.model==models(j)&E.epsilon==.1,:);yy=q+.15*(j-2.5);plot(ax,[z.C_lower z.C_upper],[yy yy],'-','Color',colors(j,:));end,end;xline(ax,0,':');yticks(ax,1:12);yticklabels(ax,string(ix));ylabel(ax,'Near-boundary registered entry');xlabel(ax,'Competition-index interval');panel(ax,'c');
ax=nexttile(t);z=N(N.epsilon==.1,:);vv=zeros(5,3);for j=1:5,a=z(z.model==models(j),:);vv(j,:)=[a.main_possible a.side_possible a.weld_possible];end;bb=bar(ax,vv,'grouped');for j=1:3,bb(j).FaceColor=gc(j,:);end;xticks(ax,1:5);xticklabels(ax,{'All','Main','Side','Weld','Shared'});xlabel(ax,'Perturbed groups at 10%');ylabel(ax,'Entries admitting each group');legend(ax,{'Main bolts','Side bolts','Welds'},'Location','northoutside','NumColumns',3,'Box','off');panel(ax,'d');
fatigue.export_figure(f,figout,'F30_selective_group_uncertainty');fatigue.writecsvfull(E,fullfile(figout,'F30_selective_group_uncertainty_data.csv'));fatigue.writecsvfull(caseData,fullfile(figout,'F30_three_group_identity.csv'));close(f);
                                                                              
P=readtable(fullfile(root,'data','spectrum_distance_weights.csv'));G=readtable(fullfile(root,'data','spectrum_distance_response.csv'),'TextType','string');B=readtable(fullfile(root,'data','spectrum_distance_switches.csv'),'TextType','string');Q=readtable(fullfile(root,'data','spectrum_distance_gap.csv'),'TextType','string');
[f,t]=newfig();ax=nexttile(t);plot(ax,[0;P.bin_fraction],[0;P.source_cumulative],'-','Color',blue);hold(ax,'on');plot(ax,[0 1],[0 1],'--','Color',green);xlabel(ax,'Fraction of occupied bins');ylabel(ax,'Cumulative normalized weight');legend(ax,{'Source count','Equal bin'},'Location','northoutside','NumColumns',2,'Box','off');xlim(ax,[0 1]);ylim(ax,[0 1]);panel(ax,'a');
ax=nexttile(t);hold(ax,'on');res=["EC3","F1","W3"];rc=[blue;gray;orange];for j=1:3,g=G(G.job=="kk_r030"&G.population=="main"&G.branch=="descending"&G.scenario==res(j)&G.TV_from_source>0,:);[~,ii]=sort(g.TV_from_source);g=g(ii,:);plot(ax,g.TV_from_source,g.accumulation_over_source,'-','Color',rc(j,:));end;set(ax,'XScale','log','YScale','log');xlabel(ax,'Total variation from source weights');ylabel(ax,'Main-bolt damage ratio');ylim(ax,[.8 1e6]);legend(ax,cellstr(res),'Location','northoutside','NumColumns',3,'Box','off');panel(ax,'b');
ax=nexttile(t);hold(ax,'on');for j=1:3,for br=["ascending","descending"],b=B(B.population=="main"&B.scenario==res(j)&B.branch==br,:);marker='o';if br=="descending",marker='s';end;scatter(ax,b.TV_from_source,b.accumulation_over_source,28,rc(j,:),marker);end,end;set(ax,'XScale','log','YScale','log');xlabel(ax,'Total variation at point switch');ylabel(ax,'Main-bolt damage ratio');ylim(ax,[.95 3.4]);panel(ax,'c');
ax=nexttile(t);hold(ax,'on');for j=1:3,q=Q(Q.population=="main"&Q.scenario==res(j)&Q.max_relative_gap>0,:);scatter(ax,q.TV_at_peak_gap,100*q.max_relative_gap,26,rc(j,:),'filled');end;q=Q(Q.population=="weld_normal"&Q.max_relative_gap>0,:);scatter(ax,q.TV_at_peak_gap,100*q.max_relative_gap,26,green,'s');set(ax,'XScale','log','YScale','log');xlabel(ax,'Total variation at peak overestimate');ylabel(ax,'Endpoint-envelope overestimate (%)');legend(ax,{'EC3 main','F1 main','W3 main','Normal weld'},'Location','northoutside','NumColumns',2,'Box','off');panel(ax,'d');fatigue.export_figure(f,figout,'F31_weight_distance_and_migration');fatigue.writecsvfull(G,fullfile(figout,'F31_weight_distance_and_migration_data.csv'));close(f);
end
function [f,t]=newfig()
f=figure('Visible','off','Units','centimeters','Position',[2 2 20 16]);t=tiledlayout(f,2,2,'TileSpacing','compact','Padding','loose');
end
function panel(ax,c)
box(ax,'off');ax.TickDir='out';text(ax,.015,.98,['(' c ')'],'Units','normalized','VerticalAlignment','top','FontWeight','bold','FontSize',11,'BackgroundColor','w','Margin',1);
end
