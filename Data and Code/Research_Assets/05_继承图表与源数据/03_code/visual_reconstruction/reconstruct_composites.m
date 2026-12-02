function reconstruct_composites(r)
C=fullfile(r,'05_继承图表与源数据','03_code','visual_reconstruction');I=fullfile(C,'input_figures');O=fullfile(r,'05_继承图表与源数据','07_reconstructed_results');blue=[0 .349 .639];gray=[.380 .431 .459];
                                                                                 
h=canvas(167);axs=[];allx=[];ally=[];
for name={'FigS28','FigS29','FigS30'}
 [a,xx,yy]=copyaxes(fullfile(I,[name{1} '.fig']),h);axs=[axs a];allx=[allx xx];ally=[ally yy];
end
p=[.13 .70 .33 .21;.63 .70 .33 .21;.13 .41 .33 .21;.63 .41 .33 .21;.13 .12 .33 .21;.63 .12 .33 .21];
format(h,axs,p);for j=1:6,namedlegend(axs(j));end;legend(axs(2),'off');lg=legend(axs(1));lg.Units='normalized';lg.Position=[.18 .962 .76 .03];lg.NumColumns=3;lg=legend(axs(6));lg.Units='normalized';lg.Position=[.64 .33 .33 .025];lg.NumColumns=2;
export(h,O,'Weld_geometry_and_path_sensitivity',167,axs,struct('source_assets',{{'Fig. S28','Fig. S29','Fig. S30'}},'source_numeric_channels',numel(allx),'all_original_channels_retained',true));close(h);
                                                                                    
h=canvas(145);[axs,~,~]=copyaxes(fullfile(I,'FigS16.fig'),h);d=jsondecode(fileread(fullfile(C,'beam_resultant_bounds.json')));assert(isequal(size(d.bounds),[2 3 8]));labels={'SF1 bound (N)','SM1 bound (N mm)','SM2 bound (N mm)'};col=[blue;gray];marks={'o','s'};styles={'-','--'};
for k=1:3
 a=axes(h);hold(a,'on');for chord=1:2,for radius=1:2
  inds=(radius-1)*4+(1:4);y=reshape(d.bounds(chord,k,inds),1,[]);face='w';if radius==2,face=col(chord,:);end
  plot(a,1:4,y,'Color',col(chord,:),'LineStyle',styles{chord},'LineWidth',1.25,'Marker',marks{radius},'MarkerFaceColor',face,'MarkerSize',3.5,'DisplayName',sprintf('%s chord, radius %s mm',pick(chord,'Deformed','Initial'),pick(radius,'12.095','21.653')));
 end,end
 set(a,'YScale','log','YLim',[1e-11 1e4],'YTick',[1e-10 1e-6 1e-2 1e2],'XLim',[.7 4.3],'XTick',1:4,'YGrid','on','YMinorGrid','off');xlabel(a,'Biaxial increment');ylabel(a,labels{k});axs=[axs a];
end
p=[.13 .67 .33 .22;.63 .67 .33 .22;.11 .18 .22 .25;.44 .18 .22 .25;.77 .18 .22 .25];format(h,axs,p);
lg=namedlegend(axs(1));lg.Units='normalized';lg.Position=[.17 .95 .80 .045];lg.NumColumns=2;lg.FontSize=8;lg.Box='off';
lg=namedlegend(axs(3));lg.Units='normalized';lg.Position=[.18 .48 .77 .07];lg.NumColumns=2;lg.FontSize=8;lg.Box='off';
export(h,O,'Beam_kinematics_and_resultant_recovery',145,axs,struct('source_assets',{{'Fig. S16','Fig. S17'}},'exact_original_resultant_values',numel(d.bounds),'bounds',d.bounds));close(h);
                                                                                         
h=canvas(132);[axs,~,~]=copyaxes(fullfile(I,'FigS12.fig'),h);d=jsondecode(fileread(fullfile(C,'connector_coefficient_display_data.json')));a=axes(h);hold(a,'on');b=axes(h);hold(b,'on');
for j=1:3
 q=d.rows(j);plot(a,[q.lo q.hi],[j-.10 j-.10],'-o','Color',blue,'MarkerFaceColor','w','LineWidth',1.25,'MarkerSize',3.5,'DisplayName',pick(j,'Direct',''));
 plot(a,[q.lo q.hi],[j+.10 j+.10],'--s','Color',gray,'MarkerFaceColor','w','LineWidth',1.25,'MarkerSize',3.5,'HandleVisibility','off');
 plot(b,[0 q.alternative],[j j],'-','Color',[.78 .81 .83],'LineWidth',.85,'HandleVisibility','off');plot(b,q.alternative,j,'x','Color',gray,'LineWidth',.85,'MarkerSize',3.5,'HandleVisibility','off');
end
for v=[a b],v.YDir='reverse';v.YLim=[.5 3.5];v.YTick=1:3;v.YTickLabel={d.rows.label};xline(v,0,':','Color',gray,'LineWidth',.65);xlabel(v,'Stiffness deviation (%)');end
a.XLim=[-.045 .035];a.XTick=[-.04 -.02 0 .02];b.XLim=[-25 40];b.XTick=[-20 0 20 40];axs=[axs a b];p=[.10 .70 .22 .20;.43 .70 .22 .20;.76 .70 .22 .20;.19 .18 .29 .30;.69 .18 .29 .30];format(h,axs,p);
plot(a,nan,nan,'--s','Color',gray,'MarkerFaceColor','w','LineWidth',1.25,'MarkerSize',3.5,'DisplayName','Proxy');lg=namedlegend(a);lg.Units='normalized';lg.Position=[.20 .52 .30 .04];lg.NumColumns=2;lg.FontSize=8;lg.Box='off';
aa=findall(h,'Type','axes');for av=reshape(aa,1,[]),ss=string(av.XTickLabel);if any(ss=="F_x")&&any(ss=="F_y")&&any(ss=="F_z"),ss(ss=="F_x")="{\it F}_{\it x}";ss(ss=="F_y")="{\it F}_{\it y}";ss(ss=="F_z")="{\it F}_{\it z}";av.XTickLabel=cellstr(ss);av.TickLabelInterpreter='tex';end,end
text(b,.5,1.10,'Excluded by local forces','Units','normalized','HorizontalAlignment','center','FontSize',8,'FontName','Times New Roman');
export(h,O,'Connector_calibration_and_identifiability',132,axs,struct('source_assets',{{'Fig. S12','Fig. S23'}},'coefficient_data',d,'saved_exact_endpoints',6));close(h);

                                                                                
h=canvas(174);[aa,~,~]=copyaxes(fullfile(I,'FigS13.fig'),h);[bb,~,~]=copyaxes(fullfile(I,'FigS14.fig'),h);delete(bb(1));axs=[aa bb(2:3)];T=readtable(fullfile(C,'pretension_compatibility_data.csv'),'TextType','string');a=axes(h);hold(a,'on');models=unique(T.model,'stable');cols=[blue;gray;gray;gray];
for j=1:numel(models),Q=T(T.model==models(j),:);assert(height(Q)==4);for k=1:4,patch(a,[k-.45 k+.45 k+.45 k-.45],[j-.35 j-.35 j+.35 j+.35],[.96 .97 .98],'EdgeColor','none');text(a,k,j,string(Q.closed_intersections(k)),'Color',cols(j,:),'HorizontalAlignment','center','FontSize',8);end,end
set(a,'XLim',[.5 4.5],'YLim',[.5 4.5],'YDir','reverse','XTick',1:4,'XTickLabel',{'5/46','6/405','7/405','8/46'},'YTick',1:4,'YTickLabel',models);xlabel(a,'Step / increment');axs=[axs a];
b=axes(h);hold(b,'on');for j=1:2,Q=T(T.model==models(j),:);for k=1:4,plot(b,[k k]+(j-1.5)*.16,[Q.min_abs_center_mm(k) Q.max_abs_center_mm(k)],'-o','Color',cols(j,:),'MarkerFaceColor','w','MarkerSize',3.5,'LineWidth',1.25,'DisplayName',pick(k,models(j),''));end,end
plot(b,.92,5.64e-15,'d','Color',[.1 .15 .2],'MarkerFaceColor',[.1 .15 .2],'MarkerSize',3.5,'DisplayName','Single exception');set(b,'YScale','log','YLim',[1e-18 1e-6],'YTick',[1e-17 1e-14 1e-11 1e-8 1e-6],'XLim',[.5 4.5],'XTick',1:4,'XTickLabel',{'5/46','6/405','7/405','8/46'});xlabel(b,'Step / increment');ylabel(b,'Absolute centre difference (mm)');axs=[axs b];
p=[.13 .72 .33 .21;.63 .72 .33 .21;.13 .42 .33 .21;.63 .42 .33 .21;.19 .105 .29 .20;.65 .105 .32 .20];format(h,axs,p);lg=namedlegend(axs(4));lg.Units='normalized';lg.Position=[.63 .51 .33 .055];lg.NumColumns=1;lg=namedlegend(b);lg.Units='normalized';lg.Position=[.58 .32 .40 .055];lg.NumColumns=2;
export(h,O,'Pretension_cut_balance_and_fixed_normal_scope',174,axs,struct('source_assets',{{'Fig. S13','Fig. S14(b,c)','Fig. S27'}},'service_comparison',table2struct(T),'installation_state','4/11','shared_time_across_sources_assumed',false));close(h);
end
function lg=namedlegend(a)
 ls=findall(a,'-property','DisplayName');ok=arrayfun(@(v)~isempty(v.DisplayName)&&~startsWith(string(v.DisplayName),'data'),ls);ls=flipud(ls(ok));if isempty(ls),lg=[];return;end;lg=legend(a,ls,cellstr(arrayfun(@(v)string(v.DisplayName),ls)),'Box','off','Location','best');lg.FontSize=8;lg.AutoUpdate='off';
end
function s=pick(i,a,b),if i==1,s=a;else,s=b;end,end
function h=canvas(H),h=figure('Visible','off','Color','w','Renderer','painters','Units','centimeters','Position',[1 1 18.3 H/10],'PaperUnits','centimeters','PaperSize',[18.3 H/10],'PaperPosition',[0 0 18.3 H/10],'InvertHardcopy','off');end
function [axs,xs,ys]=copyaxes(path,h)
 f=openfig(path,'invisible');a=findall(f,'Type','axes');p=vertcat(a.Position);a=a(p(:,4)>=.1);p=vertcat(a.Position);[~,o]=sortrows([-round(p(:,2)*20),p(:,1)]);a=a(o);axs=gobjects(1,numel(a));xs={};ys={};
 for j=1:numel(a)
  orig=findall(a(j),'-property','XData');xx=arrayfun(@(v)v.XData,orig,'UniformOutput',false)';yy=arrayfun(@(v)v.YData,orig,'UniformOutput',false)';axs(j)=copyobj(a(j),h);new=findall(axs(j),'-property','XData');assert(numel(orig)==numel(new));for k=1:numel(new),assert(isequaln(new(k).XData,xx{k})&&isequaln(new(k).YData,yy{k}));end;xs=[xs xx];ys=[ys yy];
 end
 close(f);
end
function format(h,axs,p)
 all=findall(h);for k=1:numel(all),v=all(k);if isprop(v,'FontName'),v.FontName='Times New Roman';end;if isprop(v,'FontSize'),v.FontSize=8;end;if isprop(v,'MarkerSize'),v.MarkerSize=3.5;end;if isprop(v,'LineWidth'),if strcmp(v.Type,'axes')||strcmp(v.Type,'constantline'),v.LineWidth=.65;elseif strcmp(v.Type,'line')&&~strcmp(v.LineStyle,'none'),v.LineWidth=1.25;else,v.LineWidth=.85;end,end;end
 tx=findall(h,'type','text');for k=1:numel(tx),if ischar(tx(k).String)&&~isempty(regexp(strtrim(tx(k).String),'^\([a-z]\)$','once')),delete(tx(k));end,end
 for j=1:numel(axs),a=axs(j);a.Units='normalized';a.Position=p(j,:);a.FontSize=8;a.LabelFontSizeMultiplier=1;a.Title.String='';a.XLabel.FontSize=8;a.YLabel.FontSize=8;a.Box='off';annotation(h,'textbox',[max(.005,p(j,1)-.09) p(j,2)+p(j,4)+.02 .07 .035],'String',['(' char(96+j) ')'],'FontSize',9,'FontName','Times New Roman','FontWeight','bold','EdgeColor','none','Margin',0);end
end
function export(h,O,id,H,axs,meta)
 folder=fullfile(O,id);if ~exist(folder,'dir'),mkdir(folder);end;base=fullfile(folder,id);drawnow;savefig(h,[base '.fig']);print(h,[base '.pdf'],'-dpdf','-painters');print(h,[base '.emf'],'-dmeta');print(h,[base '.svg'],'-dsvg');print(h,[base '.png'],'-dpng','-r220');meta.width_mm=183;meta.height_mm=H;meta.panels=numel(axs);f=fopen([base '.numeric_verified.json'],'w','n','UTF-8');fwrite(f,jsonencode(meta),'char');fclose(f);disp(['Reconstructed ',id]);
end