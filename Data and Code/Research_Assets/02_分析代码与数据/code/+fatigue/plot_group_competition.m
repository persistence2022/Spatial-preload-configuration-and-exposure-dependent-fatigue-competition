function count=plot_group_competition(root)
G=readtable(fullfile(root,'data','three_group_mixture_grid.csv'),'TextType','string');
V=readtable(fullfile(root,'data','continuous_weight_family_system_competition.csv'),'TextType','string');
Q=readtable(fullfile(root,'data','three_group_mixture_summary.csv'),'TextType','string');
assert(height(V)==36 && height(Q)==36 && all(Q.bolt_weld_switches==0));
blue=[0 89 163]/255;green=[5 117 92]/255;gray=[97 110 117]/255;amber=[209 87 20]/255;
out=fullfile(root,'figures');f=figure('Visible','off','Units','centimeters','Position',[2 2 19 15]);t=tiledlayout(f,2,2,'TileSpacing','compact','Padding','loose');
wd=["weld","weld_normal"];
for j=1:2
 ax=nexttile(t);hold(ax,'on');g=G(G.retention==.3 & G.branch=="descending" & G.resistance=="W3" & G.weld_definition==wd(j) & G.equal_bin_fraction>0,:);
 plot(ax,g.equal_bin_fraction,g.main,'-','Color',blue);plot(ax,g.equal_bin_fraction,g.side,'--','Color',gray);plot(ax,g.equal_bin_fraction,g.weld,':','Color',green);
 set(ax,'XScale','log','YScale','log');vals=[g.main;g.side;g.weld];ylim(ax,[min(vals)/1.3 max(vals)*1.3]);yticks(ax,10.^(ceil(log10(min(vals)/1.3)):2:floor(log10(max(vals)*1.3))));xlabel(ax,'Equal-bin weight fraction, 1 - {\it\lambda}');ylabel(ax,'Normalized accumulation');legend(ax,{'Main bolts','Side bolts','Welds'},'Location','northoutside','NumColumns',3,'Box','off');panel(ax,char('a'+j-1));
end
ax=nexttile(t);hold(ax,'on');rr=[.3 .6 1];cc=[blue;amber;gray];rmk={'s','^','o'};hh=gobjects(0);labs={};for k=1:3,for j=1:2,g=G(G.retention==rr(k) & G.branch=="descending" & G.resistance=="W3" & G.weld_definition==wd(j) & G.equal_bin_fraction>0,:);sty='-';if j==2,sty='--';end;hh(end+1)=plot(ax,g.equal_bin_fraction,g.C,'LineStyle',sty,'Color',cc(k,:),'Marker',rmk{k},'MarkerIndices',unique(round(linspace(1,height(g),7))),'MarkerSize',3);labs{end+1}=sprintf('{\\itr} = %.2f, %s',rr(k),replace(wd(j),["weld_normal","weld"],["normal","sector"]));end,end
 set(ax,'XScale','log');yline(ax,0,':','HandleVisibility','off');xlabel(ax,'Equal-bin weight fraction, 1 - {\it\lambda}');ylabel(ax,'Competition index');legend(ax,hh,labs,'Location','northoutside','NumColumns',2,'Box','off','FontSize',9);panel(ax,'c');
ax=nexttile(t);hold(ax,'on');for k=1:height(V),c=green;if V.min_C(k)>0,c=blue;end;plot(ax,[k k],[V.min_C(k) V.max_C(k)],'-','Color',c);scatter(ax,k,V.min_C(k),12,c,'o');scatter(ax,k,V.max_C(k),12,c,'s');end;yline(ax,0,':');xlabel(ax,'Registered conditional weight family');ylabel(ax,'Exact continuous-family index range');panel(ax,'d');
drawnow;name='F29_point_and_group_competition';fatigue.export_figure(f,out,name);fatigue.writecsvfull(G,fullfile(out,[name '_data.csv']));fatigue.writecsvfull(V,fullfile(out,[name '_exact_ranges.csv']));close(f);
fatigue.writejson(fullfile(root,'results','formal','group_competition_plot_summary.json'),struct('families',height(Q),'group_switches',sum(Q.group_switches),'bolt_weld_switches',sum(Q.bolt_weld_switches),'weld_dominant_all_lambda',sum(V.max_C<0),'bolt_dominant_all_lambda',sum(V.min_C>0),'separate_certifications','Root and source-contract agent rational analyses agree'));
count=1;
end
function panel(ax,letter)
box(ax,'off');ax.TickDir='out';lim=ylim(ax);if strcmp(ax.YScale,'log'),ll=log(lim);ylim(ax,exp([ll(1) ll(2)+.12*diff(ll)]));else,ylim(ax,[lim(1) lim(2)+.12*diff(lim)]);end;text(ax,.015,.98,['(' letter ')'],'Units','normalized','VerticalAlignment','top','FontWeight','bold','FontSize',11,'BackgroundColor','w','Margin',1);
end
