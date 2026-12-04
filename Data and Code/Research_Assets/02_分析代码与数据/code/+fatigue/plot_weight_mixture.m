function count=plot_weight_mixture(root)
                                                                             
S=readtable(fullfile(root,'data','pointwise_weight_mixture_envelope_segments.csv'),'TextType','string');
Z=readtable(fullfile(root,'data','pointwise_weight_mixture_envelope_summary.csv'),'TextType','string');
out=fullfile(root,'figures');blue=[0 89 163]/255;green=[5 117 92]/255;gray=[97 110 117]/255;amber=[209 87 20]/255;
G=table;
for k=1:height(Z)
 z=Z(k,:);s=S(S.job==z.job & S.branch==z.branch & S.population==z.population & S.scenario==z.scenario,:);
 assert(height(s)==z.active_segments);
 lam=unique([0;1;(1-logspace(-8,0,301))';s.lambda_start;s.lambda_end]);
 y=(1-lam)*s.normalized_equal'+lam*s.normalized_source';[actual,ix]=max(y,[],2);
 upper=(1-lam)*max(s.normalized_equal)+lam*max(s.normalized_source);
 assert(all(upper>=actual-1e-14*max(upper)));
 g=table(repmat(z.job,numel(lam),1),repmat(s.retention(1),numel(lam),1),repmat(z.branch,numel(lam),1),repmat(z.population,numel(lam),1),repmat(z.scenario,numel(lam),1),lam,actual,upper,(upper-actual)./actual,ix,'VariableNames',{'job','retention','branch','population','scenario','lambda','pointwise_envelope','mix_of_endpoint_maxima','relative_overestimate','active_segment'});
 G=[G;g]; %#ok<AGROW>
end
f=figure('Visible','off','Units','centimeters','Position',[2 2 19 15]);t=tiledlayout(f,2,2,'TileSpacing','compact','Padding','loose');
ax=nexttile(t);hold(ax,'on');g=select(G,.3,"descending","main","W3");valid=g.lambda<1 & g.lambda>.99;
plot(ax,1-g.lambda(valid),g.pointwise_envelope(valid),'-','Color',blue);plot(ax,1-g.lambda(valid),g.mix_of_endpoint_maxima(valid),'--','Color',gray);set(ax,'XScale','log','YScale','log');xlabel(ax,'Equal-bin weight fraction, 1 - {\it\lambda}');ylabel(ax,'Normalized main-bolt accumulation');legend(ax,{'Pointwise envelope','Mix of endpoint maxima'},'Location','northoutside','Box','off');panel(ax,'a');
ax=nexttile(t);hold(ax,'on');names={};for res=["F1","W3"],for branch=["ascending","descending"],g=select(G,.3,branch,"main",res);valid=g.lambda<1 & g.lambda>.99;sty='-';if branch=="descending",sty='--';end;c=gray;if res=="W3",c=amber;end;plot(ax,1-g.lambda(valid),100*g.relative_overestimate(valid),'LineStyle',sty,'Color',c);names{end+1}=char(res+" "+replace(replace(branch,"ascending","A"),"descending","D"));end,end
set(ax,'XScale','log');xlabel(ax,'Equal-bin weight fraction, 1 - {\it\lambda}');ylabel(ax,'Overestimate of pointwise envelope (%)');legend(ax,names,'Location','northoutside','NumColumns',2,'Box','off');panel(ax,'b');
ax=nexttile(t);hold(ax,'on');for branch=["ascending","descending"],g=select(G,.3,branch,"weld_normal","D");valid=g.lambda>.9;sty='-';if branch=="descending",sty='--';end;plot(ax,g.lambda(valid),100*g.relative_overestimate(valid),'LineStyle',sty,'Color',green);end
xlabel(ax,'Source-count weight fraction, {\it\lambda}');ylabel(ax,'Fixed-normal weld overestimate (%)');legend(ax,{'Ascending','Descending'},'Location','northoutside','NumColumns',2,'Box','off');panel(ax,'c');
ax=nexttile(t);hold(ax,'on');s=S(S.population=="main" & S.lambda_start>0,:);ret=[.3 .6 1];rs=["EC3","F1","W3"];cc=[blue;gray;amber];mk={'o','s','^'};for j=1:3,for b=1:2,br=["ascending","descending"];q=s(s.scenario==rs(j) & s.branch==br(b),:);xx=zeros(height(q),1);for n=1:height(q),xx(n)=find(ret==q.retention(n))+.1*(j-2)+.025*(2*b-3);end;scatter(ax,xx,1-q.lambda_start,30,cc(j,:),mk{b},'HandleVisibility','off');end;plot(ax,nan,nan,'Color',cc(j,:),'Marker','o','LineStyle','none','DisplayName',char(rs(j)));end
set(ax,'YScale','log');xticks(ax,1:3);xticklabels(ax,{'0.30','0.60','1.00'});xlim(ax,[.6 3.4]);xlabel(ax,'Nominal main-bolt preload retention');ylabel(ax,'Equal-bin fraction at point switch');legend(ax,'Location','northoutside','NumColumns',3,'Box','off');panel(ax,'d');
drawnow;name='F28_pointwise_spectrum_mixture';fatigue.export_figure(f,out,name);fatigue.writecsvfull(G,fullfile(out,[name '_data.csv']));close(f);
fatigue.writejson(fullfile(root,'results','formal','weight_mixture_plot_summary.json'),struct('lineages',height(Z),'certified_segments',height(S),'lineages_with_point_switch',sum(Z.interior_switches>0),'plot_rows',height(G),'condition','Convex mixture of two normalized saved accumulations only','maximum_relative_overestimate_on_augmented_grid',max(G.relative_overestimate)));
count=1;
end
function g=select(G,r,b,p,s)
g=G(G.retention==r & G.branch==b & G.population==p & G.scenario==s,:);
end
function panel(ax,letter)
box(ax,'off');ax.TickDir='out';lim=ylim(ax);if strcmp(ax.YScale,'log'),ll=log(lim);ylim(ax,exp([ll(1) ll(2)+.12*diff(ll)]));else,ylim(ax,[lim(1) lim(2)+.12*diff(lim)]);end;text(ax,.015,.98,['(' letter ')'],'Units','normalized','VerticalAlignment','top','FontWeight','bold','FontSize',11,'BackgroundColor','w','Margin',1);
end
