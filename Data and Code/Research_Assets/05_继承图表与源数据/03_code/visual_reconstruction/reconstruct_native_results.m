function reconstruct_native_results(r,selected)

                                                                                  

C=fullfile(r,'05_继承图表与源数据','03_code','visual_reconstruction');plans=jsondecode(fileread(fullfile(C,'native_reconstruction_plan.json')));out=fullfile(r,'05_继承图表与源数据','07_reconstructed_results');if ~exist(out,'dir'),mkdir(out);end

suffix='';if nargin>1,plans=plans(ismember(string({plans.id}),string(selected)));suffix=['_' strjoin(cellstr(string(selected)),'_')];end

records=struct([]);

for i=1:numel(plans)

 q=plans(i);content_scale=(q.height_mm-q.header_reserve_mm)/q.height_mm;s=fullfile(C,'input_figures',q.file);h=openfig(s,'invisible');h.Color='w';h.Renderer='painters';h.Units='centimeters';h.Position=[1 1 18.3 q.height_mm/10];h.PaperUnits='centimeters';h.PaperSize=[18.3 q.height_mm/10];h.PaperPosition=[0 0 18.3 q.height_mm/10];h.InvertHardcopy='off';

 original=findall(h,'-property','XData');before=cell(size(original));for k=1:numel(original),before{k}={original(k).XData,original(k).YData};end

 axs=findall(h,'type','axes');pos=vertcat(axs.Position);dummy=axs(pos(:,4)<.1);axs=axs(pos(:,4)>=.1);for v=reshape(axs,1,[]),v.Parent=h;end;pos=vertcat(axs.Position);[~,ord]=sortrows([-round(pos(:,2)*20),pos(:,1)]);axs=axs(ord);

                                                                               

 tx=findall(h,'type','text');for k=1:numel(tx),if ischar(tx(k).String)&&~isempty(regexp(strtrim(tx(k).String),'^\([a-z]\)$','once')),delete(tx(k));end,end

 anns=findall(h,'-isa','matlab.graphics.shape.TextBox');for k=1:numel(anns),if ischar(anns(k).String)&&~isempty(regexp(strtrim(anns(k).String),'^\([a-z]\)$','once')),delete(anns(k));end,end

 extra={};

 if strcmp(q.id,'Fig08')

                                                                                       

  for j=1:2

   lines=findall(axs(j),'type','line');ns=arrayfun(@(v)numel(v.XData),lines);[~,ix]=max(ns);v=lines(ix);ys=sort(v.YData(:));if j==1,a=axes(h);hold(a,'on');end;cols=[0 .349 .639;.0196 .4588 .3608];labs={'DNV','IIW'};plot(a,ys,(1:numel(ys))'/numel(ys),'Color',cols(j,:),'LineWidth',1.25,'DisplayName',labs{j},'Tag','derived_exact_empirical_CDF');xlabel(a,'Damage gain, {\it g}');ylabel(a,'Fraction of eligible point pairs');ylim(a,[0 1]);grid(a,'on');if j==2,axs(end+1)=a;legend(a,'Location','southeast','Box','off');end;extra{j}=struct('kind','empirical_cdf','source_points',numel(ys),'x',ys,'y',(1:numel(ys))'/numel(ys));

  end

 elseif strcmp(q.id,'Fig19')

                                                                                      

  for j=1:2

   a=axes(h);hold(a,'on');lines=findall(axs(j),'type','line');zerosN=0;totalN=0;

   for z=1:numel(lines)

    v=lines(z);if numel(v.YData)<100,continue;end

    y=v.YData(:);positive=sort(y(y>0));zerosN=zerosN+sum(y==0);totalN=totalN+numel(y);[~,fid]=max(v.Color);lab=v.DisplayName;if isempty(lab),if fid==2,lab='IIW';else,lab='DNV';end,end

    semilogy(a,(1:numel(positive))'/numel(positive),positive,'Color',v.Color,'LineWidth',1.25,'DisplayName',lab,'Tag','derived_positive_empirical_CDF');

   end

   a.YScale='log';xlabel(a,'Fraction of positive entries');ylabel(a,'Difference / mapped limit');xlim(a,[0 1]);grid(a,'on');text(a,.03,.96,sprintf('Exact zeros  %d / %d',zerosN,totalN),'Units','normalized','VerticalAlignment','top','FontSize',8,'Tag','zero_count');axs(end+1)=a;extra{j}=struct('kind','positive_empirical_cdf','exact_zeros',zerosN,'total_numeric_entries',totalN);

  end

 end

 n=numel(axs);

 if n==2,p=[.115 .24 .345 .64;.615 .24 .345 .64];

 elseif n==3,p=[.125 .60 .335 .29;.615 .60 .335 .29;.18 .12 .77 .32];if strcmp(q.id,'Fig11'),p=[.07 .56 .88 .30;.14 .13 .33 .30;.64 .13 .33 .30];end

 elseif n==4,p=[.115 .60 .345 .31;.615 .60 .345 .31;.115 .16 .345 .31;.615 .16 .345 .31];if strcmp(q.id,'Fig16'),p=[.115 .63 .345 .27;.615 .63 .345 .27;.115 .13 .345 .27;.615 .13 .345 .27];end

 elseif n==5,p=[.075 .59 .26 .32;.395 .59 .26 .32;.715 .59 .26 .32;.12 .12 .33 .32;.62 .12 .33 .32];

 elseif n==7,p=[.12 .71 .22 .21;.445 .71 .22 .21;.77 .71 .22 .21;.12 .40 .22 .21;.445 .40 .22 .21;.77 .40 .22 .21;.18 .10 .76 .21];

 elseif n==6,p=[.115 .70 .345 .22;.615 .70 .345 .22;.115 .41 .345 .22;.615 .41 .345 .22;.115 .12 .345 .22;.615 .12 .345 .22];

 else,p=zeros(n,4);for j=1:n,p(j,:)=[.13 .10+(n-j)*.85/n .82 .64/n];end

 end

 p(:,2)=p(:,2)*content_scale;p(:,4)=p(:,4)*content_scale;

 for j=1:n

  a=axs(j);a.Units='normalized';a.Position=p(j,:);a.FontName='Times New Roman';a.FontSize=8;a.LabelFontSizeMultiplier=1;a.TitleFontSizeMultiplier=1;a.LineWidth=.65;a.Box='off';a.Title.String='';a.XLabel.FontName='Times New Roman';a.YLabel.FontName='Times New Roman';a.XLabel.FontSize=8;a.YLabel.FontSize=8;

  annotation(h,'textbox',[max(.005,p(j,1)-.085) p(j,2)+p(j,4)+.006*content_scale .07 .04*content_scale],'String',['(' char(96+j) ')'],'LineStyle','none','FontName','Times New Roman','FontSize',9,'FontWeight','bold','Margin',0,'FitBoxToText','off');

 end

 all=findall(h);for k=1:numel(all)

  a=all(k);if isprop(a,'FontName'),a.FontName='Times New Roman';end

  if isprop(a,'FontSize')&&~strcmp(a.Type,'axes'),try,a.FontSize=8;catch,end,end

  if isprop(a,'LineWidth')

   if strcmp(a.Type,'axes'),a.LineWidth=.65;elseif strcmp(a.Type,'constantline'),a.LineWidth=.65;elseif strcmp(a.Type,'line'),if strcmp(a.LineStyle,'none'),a.LineWidth=.85;else,a.LineWidth=1.25;end;else,try,a.LineWidth=.85;catch,end,end

  end

  if isprop(a,'MarkerSize'),a.MarkerSize=3.5;end

  if strcmp(a.Type,'legend'),a.FontSize=8;a.Box='off';end

  if strcmp(a.Type,'line')&&~isempty(a.DisplayName)

   label=string(a.DisplayName);if contains(label,'r')&&contains(label,'='),rr=nan;if contains(label,'0.3')||contains(label,'0.30'),rr=.3;elseif contains(label,'0.6')||contains(label,'0.60'),rr=.6;elseif contains(label,'1.0'),rr=1;end

    if rr==.3,a.Color=[0 .349 .639];a.Marker='s';elseif rr==.6,a.Color=[.82 .341 .078];a.Marker='^';elseif rr==1,a.Color=[.380 .431 .459];a.Marker='o';end

   end

  end

 end

                                                                       

 for v=reshape(dummy,1,[]),v.Position=[.08 .94 .86 .035];end

 lg=findall(h,'type','legend');

 for v=reshape(lg,1,[])

  v.Units='normalized';st=string(v.String);

  if any(contains(st,'DB family'))||any(contains(st,'0.7')),v.Position=[.14 .945 .76 .035];v.Orientation='horizontal';v.NumColumns=numel(st);

  elseif strcmp(q.id,'Fig13')||strcmp(q.id,'Fig14')

   if any(contains(st,'Both'))||any(contains(st,'Decrease'))||any(contains(st,'Equal'))

    v.Position=[.20 .45 .74 .055];v.Orientation='horizontal';v.NumColumns=2;

   else,v.Position=[.20 .93 .66 .035];v.Orientation='horizontal';end

  elseif strcmp(q.id,'Fig05'),v.Position=[.26 .92 .50 .055];v.Orientation='horizontal';v.NumColumns=2;

  elseif ismember(q.id,{'FigS01','FigS04','FigS10'})

   v.Position=[.14 .935 .78 .055];v.Orientation='horizontal';v.NumColumns=2;

  elseif strcmp(q.id,'FigS02')

   v.Position=[.25 .955 .55 .025];v.Orientation='horizontal';v.NumColumns=3;

  elseif strcmp(q.id,'FigS19')

   v.Position=[.25 .95 .50 .035];v.Orientation='horizontal';v.NumColumns=2;

  elseif strcmp(q.id,'FigS33')

   v.Position=[.12 .495 .84 .06];v.Orientation='horizontal';v.NumColumns=2;

  elseif strcmp(q.id,'Fig11')

   if any(contains(st,'Main'))||any(contains(st,'Side')),v.Position=[.14 .47 .33 .055];else,v.Position=[.60 .47 .36 .075];end;v.NumColumns=2;

  elseif strcmp(q.id,'Fig12')

   v.Position=[.17 .925 .70 .04];v.NumColumns=2;v.Orientation='horizontal';

  elseif strcmp(q.id,'Fig07')

   if ancestor(v.PlotChildren(1),'axes')==axs(3),v.Position=[.20 .33 .24 .10];else,v.Position=[.68 .27 .24 .10];end;v.NumColumns=1;

  elseif strcmp(q.id,'Fig16')

   if any(contains(st,'Newly')),v.Position=[.14 .49 .35 .07];elseif any(contains(st,'Inactive')),v.Position=[.65 .49 .30 .07];else,v.Position=[.14 .935 .35 .05];end;v.NumColumns=1;

  else

   try,v.Location='best';catch,end

  end

 end

 if strcmp(q.id,'Fig07')

  ls=findall(axs(1),'type','line');ns=arrayfun(@(v)numel(v.XData),ls);ll=ls(ns>10);

  if numel(ll)==3

   cols=[0 .349 .639;.82 .341 .078;.380 .431 .459];mk={'s','^','o'};labs={'{\it r} = 0.3','{\it r} = 0.6','{\it r} = 1.0'};for z=1:3,ll(z).Color=cols(z,:);ll(z).Marker=mk{z};ll(z).DisplayName=labs{z};end

   lg=legend(axs(1),ll,labs,'Box','off','Orientation','horizontal');lg.Units='normalized';lg.Position=[.20 .95 .65 .035];lg.NumColumns=3;lg.FontSize=8;

  end

 end

 if strcmp(q.id,'Fig07')

  ls=findall(axs(2),'type','line');for z=1:numel(ls),v=ls(z);if numel(v.XData)<10,continue;end;if strcmp(v.Marker,'^'),v.Color=[0 .349 .639];v.Marker='s';elseif strcmp(v.Marker,'square'),v.Color=[.82 .341 .078];v.Marker='^';else,v.Color=[.380 .431 .459];v.Marker='o';end;end

 elseif strcmp(q.id,'Fig12')

  axs(1).YScale='log';axs(1).YLim=[10 15000];axs(1).YTick=[10 100 1000 10000];axs(2).YScale='log';axs(2).YLim=[.1 150];axs(2).YTick=[.1 1 10 100];

  for aa=reshape(axs,1,[]),bs=findall(aa,'type','bar');for bb=reshape(bs,1,[]),bb.BaseValue=aa.YLim(1);end,end

 end

 if strcmp(q.id,'Fig05')

 tx=findall(axs(1),'type','text');for z=1:numel(tx),if contains(string(tx(z).String),'0.264'),pp=tx(z).Position;pp(2)=-.38;tx(z).Position=pp;tx(z).VerticalAlignment='bottom';end,end

 end

 if strcmp(q.id,'Fig13')

  bars=findall(axs(3),'type','bar');for b=reshape(bars,1,[]),label=string(b.DisplayName);if contains(label,'Both'),b.FaceColor=[.79 .81 .82];elseif contains(label,'lower'),b.FaceColor=[0 .35 .64];elseif contains(label,'Same'),b.FaceColor=[.35 .33 .31];elseif contains(label,'higher'),b.FaceColor=[.59 .32 .65];end;b.DisplayName=strrep(char(label),'D','{\it D}');end

  lg=findall(h,'type','legend');for v=reshape(lg,1,[]),v.String=strrep(string(v.String),'D','{\it D}');end

 elseif strcmp(q.id,'Fig17')

  tx=findall(h,'type','text');for z=1:numel(tx),if ischar(tx(z).String),s=tx(z).String;s=strrep(s,'F_{f}','{\it F}_{\rm f}');s=strrep(s,', D',', {\it D}');s=strrep(s,', I',', {\it I}');s=strrep(s,'r =','{\it r} =');tx(z).String=s;end,end

  lg=findall(h,'type','legend');for v=reshape(lg,1,[]),v.String=strrep(string(v.String),'F_{f}','{\it F}_{\rm f}');end

 elseif strcmp(q.id,'FigS18')

  lg=findall(h,'type','legend');for v=reshape(lg,1,[]),if ancestor(v.PlotChildren(1),'axes')==axs(1),v.Units='normalized';v.Position=[.15 .73 .25 .14];v.NumColumns=1;v.Orientation='vertical';end;end

 end

 if strcmp(q.id,'Fig04')

  for ai=3:4

   ls=findall(axs(ai),'type','line');for z=1:numel(ls),v=ls(z);if isempty(v.XData),continue;end;t=mod(v.XData(1),1);if abs(t-.89)<.02,v.Color=[0 .349 .639];elseif abs(t)<.02,v.Color=[.82 .341 .078];elseif abs(t-.11)<.02,v.Color=[.380 .431 .459];end,end

  end

 end

 if strcmp(q.id,'Fig11')

  ls=findall(axs(1),'type','line');for z=1:numel(ls),v=ls(z);if endsWith(v.Tag,'_2'),v.Color=[.82 .341 .078];v.MarkerEdgeColor=v.Color;elseif endsWith(v.Tag,'_3'),v.Color=[.380 .431 .459];v.MarkerEdgeColor=v.Color;end,end

                                                                        

  for v=reshape(findall(h,'Type','line'),1,[]),if isempty(v.Tag)&&isempty(v.DisplayName)&&numel(v.XData)==1&&isfinite(v.XData),if strcmp(v.Marker,'diamond'),v.Color=[.82 .341 .078];v.MarkerEdgeColor=v.Color;elseif strcmp(v.Marker,'o')&&isequal(v.MarkerFaceColor,[1 1 1]),v.Color=[.380 .431 .459];v.MarkerEdgeColor=v.Color;end,end,end

  tx=findall(h,'type','text');for z=1:numel(tx),if ischar(tx(z).String),tx(z).String=strrep(strrep(tx(z).String,'Spatial 000','45° sector'),'Spatial 180','225° sector');end,end

  for z=2:3,axs(z).YTickLabel=strrep(strrep(string(axs(z).YTickLabel),'Spatial 000','45° sector'),'Spatial 180','225° sector');end

 end

 if strcmp(q.id,'FigS04'),tx=findall(h,'Type','text');for v=reshape(tx,1,[]),if ischar(v.String)&&strcmp(v.String,'Normalized energy change, R_net'),v.String='Normalized energy change, {\it R}_{\rm net}';v.Interpreter='tex';end,end,end

 if q.header_reserve_mm>0

  lg=findall(h,'type','legend');for v=reshape(lg,1,[])

   v.Units='normalized';v.Orientation='horizontal';num=numel(v.String);

   if num<=3,v.NumColumns=num;v.Position=[.16 1-5.5/q.height_mm .80 4/q.height_mm];else,v.NumColumns=2;v.Position=[.16 1-7.2/q.height_mm .80 6/q.height_mm];end

  end

 end

 if strcmp(q.id,'FigS33')
  symbolText=findall(h,'type','text');for symbolIndex=1:numel(symbolText),if ischar(symbolText(symbolIndex).String),symbolText(symbolIndex).String=strrep(strrep(symbolText(symbolIndex).String,'ΔM_x','Δ{\it M}_{\it x}'),'ΔM_y','Δ{\it M}_{\it y}');end,end

  tx=findall(h,'type','text');for z=1:numel(tx),if ischar(tx(z).String)&&strcmp(strtrim(tx(z).String),'Upper free body'),tx(z).Units='centimeters';pos=tx(z).Position;pos(2)=pos(2)+.3;tx(z).Position=pos;end,end

 end

                                                                   

 anns=findall(h,'-isa','matlab.graphics.shape.TextBox');for k=1:numel(anns),if ischar(anns(k).String)&&~isempty(regexp(strtrim(anns(k).String),'^\([a-z]\)$','once')),anns(k).FontSize=9;anns(k).FontWeight='bold';end,end

 for k=1:numel(original),assert(isequaln(original(k).XData,before{k}{1})&&isequaln(original(k).YData,before{k}{2}),'Changed original numeric channel');end

 if strcmp(q.id,'FigS34'),for tickPanel=1:2,tickAx=findall(h,'Type','axes','Tag',sprintf('paper_axes_%d',tickPanel));tickValues=tickAx.YTick;tickAx.YTick=tickValues;tickAx.YTickLabel=compose('%g',1000*tickValues);end,end

 if strcmp(q.id,'FigS10'),sharedLegend=findall(h,'Type','legend');sharedLegend.Units='normalized';legendPosition=sharedLegend.Position;legendPosition(2)=legendPosition(2)-3/75;sharedLegend.Position=legendPosition;end

 tt=findall(h,'Type','text');for tx=reshape(tt,1,[]),if ischar(tx.String)&&strcmp(tx.String,'Allowable elastic slip fraction, F_{f}'),tx.String='Allowable elastic slip fraction, {\it F}_{\rm f}';tx.Interpreter='tex';end,end

 if strcmp(q.id,'FigS02')
  tt=findall(h,'Type','text');for tx=reshape(tt,1,[]),if ischar(tx.String),tx.String=coordinate_indices(tx.String);tx.Interpreter='tex';end,end
  aa=findall(h,'Type','axes');for ax=reshape(aa,1,[]),ss=cellstr(string(ax.XTickLabel));for zz=1:numel(ss),ss{zz}=coordinate_indices(ss{zz});end;ax.XTickLabel=ss;ax.TickLabelInterpreter='tex';end
 elseif strcmp(q.id,'Fig19')
  ll=findall(h,'Type','legend');for lg=reshape(ll,1,[]),ss=cellstr(string(lg.String));for zz=1:numel(ss),ss{zz}=thickness_variable(ss{zz});end;lg.String=ss;lg.Interpreter='tex';end
  oo=findall(h);for ob=reshape(oo,1,[]),if isprop(ob,'DisplayName')&&ischar(ob.DisplayName),ob.DisplayName=thickness_variable(ob.DisplayName);end,end
 end
 if strcmp(q.id,'Fig05')
 for t=reshape(findall(h,'Type','textboxshape'),1,[])
  if any(startsWith(string(t.String),'Same free body')),t.String='Signed projections use the same free body and moment origin.';end
 end
 elseif strcmp(q.id,'Fig14')
 for t=reshape(findall(h,'Type','Text'),1,[])
  if ischar(t.String)&&startsWith(t.String,'Main EC3:'),t.String='Main EC3 {\it D} = 0 at both ratios';end
  if ischar(t.String)&&startsWith(t.String,'Max. change:'),t.String='Max. change 7.97 \times 10^{-5}%';end
 end
 elseif strcmp(q.id,'Fig16')
 for t=reshape(findall(h,'Type','Text'),1,[])
  if ~ischar(t.String),continue,end
  if ismember(string(t.String),["15.00","2.36","6.36"])
   bars=findall(ancestor(t,'axes'),'Type','bar');whichBar=bars(arrayfun(@(bb)any(bb.XData==t.Position(1)),bars));assert(isscalar(whichBar));value=whichBar.YData(whichBar.XData==t.Position(1));assert(abs(value-(t.Position(2)-.45))<1e-9);t.VerticalAlignment='bottom';t.String=sprintf('%.4f',value);
  elseif startsWith(t.String,'6.36 \times'), t.String='Factor at {\it p}_0 \times reselection factor';
  elseif startsWith(t.String,'Nominal preload retention'), t.String='Nominal main-bolt preload ratio, {\it r}';
  elseif startsWith(t.String,'Preload retention:'), t.String='Nominal ratio {\it r} from 1.0 to 0.3';
  elseif startsWith(t.String,'Cutoff = '),t.String='Cutoff = 17.9923 MPa';
  end
 end
 for lg=reshape(findall(h,'Type','legend'),1,[])
  seriesLabels=string(lg.String);if any(contains(seriesLabels,'main 16')),lg.String=cellstr(replace(seriesLabels,': main','  main'));end
  if any(contains(seriesLabels,'Persistent')),lg.String=cellstr(seriesLabels);end
  if any(contains(seriesLabels,'Activated')),lg.Position(2)=lg.Position(2)-.018;end
 end
 for a=reshape(findall(h,'Type','axes'),1,[])
  seriesLabels=string(a.XTickLabel);if any(contains(seriesLabels,'main 16')),a.XTickLabel=cellstr(replace(seriesLabels,': main','  main'));end
 end
 end
 dest=fullfile(out,q.id);if ~exist(dest,'dir'),mkdir(dest);end;base=fullfile(dest,q.id);drawnow;savefig(h,[base '.fig']);print(h,[base '.pdf'],'-dpdf','-painters');print(h,[base '.emf'],'-dmeta');print(h,[base '.svg'],'-dsvg');print(h,[base '.png'],'-dpng','-r220');

 records(i).id=q.id;records(i).source=s;records(i).destination=base;records(i).source_channels=numel(original);records(i).source_coordinates_unchanged=true;records(i).derived_views=extra;records(i).width_mm=183;records(i).height_mm=q.height_mm;records(i).panels=n;close(h);disp(['Rebuilt ',q.id]);

end

f=fopen(fullfile(r,'Reconstruction_Support','visual_reconstruction',['native_results_reconstructed' suffix '.json']),'w','n','UTF-8');fwrite(f,jsonencode(records),'char');fclose(f);

end
function s=coordinate_indices(s)
for component={'x','y','z'}
 c=component{1};
 for variable={'F','M'}
  v=variable{1};s=strrep(s,['{\it ' v '}_' c],['{\it ' v '}_{\it ' c '}']);
  if strcmp(s,[v '_' c]),s=['{\it ' v '}_{\it ' c '}'];end
 end
end
end
function s=thickness_variable(s)
if strcmp(s,'IIW, 0.4t / 1.0t'),s='IIW, 0.4{\it t} / 1.0{\it t}';end
if strcmp(s,'DNV A, 0.5t / 1.5t'),s='DNV A, 0.5{\it t} / 1.5{\it t}';end
end
