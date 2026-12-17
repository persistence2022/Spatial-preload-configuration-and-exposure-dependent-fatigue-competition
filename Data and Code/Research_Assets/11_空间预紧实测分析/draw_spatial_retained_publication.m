function draw_spatial_retained_publication(root,T,S,H)
                                                                        
                                                                       
project=fileparts(root);addpath(fullfile(project,'02_分析代码与数据','code'));
out=fullfile(root,'figures');blue=[0 89 163]/255;phase=[122 81 149]/255;gray=[97 110 117]/255;cs=[blue;phase];mk={'o','s'};sty={'-','--'};
set(groot,'defaultAxesFontName','Times New Roman','defaultTextFontName','Times New Roman','defaultAxesFontSize',8,'defaultAxesLabelFontSizeMultiplier',1,'defaultTextFontSize',8,'defaultAxesLineWidth',.65,'defaultLineLineWidth',1.25,'defaultLineMarkerSize',3.5);
f=figure('Visible','off','Units','centimeters','Position',[2 2 18.3 13.7],'Color','w','Renderer','painters');
a=polaraxes(f,'Position',[.10 .56 .35 .35],'FontName','Times New Roman','FontSize',8,'LineWidth',.65,'ThetaZeroLocation','right','ThetaDir','counterclockwise');hold(a,'on');
for k=1:2,ori=[45 225];z=sortrows(T(T.group=="main"&T.orientation_deg==ori(k),:),'angle_deg');polarplot(a,deg2rad([z.angle_deg;z.angle_deg(1)+360]),[z.command_N;z.command_N(1)]/1000,'LineStyle',sty{k},'Marker',mk{k},'Color',cs(k,:),'MarkerSize',3.5);end
rlim(a,[0 720]);rticks(a,[279.3 651.7]);thetaticks(a,0:90:270);a.RAxisLocation=135;a.GridAlpha=.25;
a.ThetaTickLabel={'0°  +X','90°  +Y','180°','270°'};
        text(a,deg2rad(232.5),922,'04','HorizontalAlignment','center','VerticalAlignment','middle','Clipping','off','FontName','Times New Roman','FontWeight','bold','FontSize',8,'Color',[0 89 163]/255);
        text(a,deg2rad(13),890,'16','HorizontalAlignment','center','VerticalAlignment','middle','Clipping','off','FontName','Times New Roman','FontWeight','bold','FontSize',8,'Color',[0 89 163]/255);
        
 a.RTickLabel={'',''};
 text(a,deg2rad(136),812,'651.7','Color',[.15 .15 .15],'FontSize',8,'FontName','Times New Roman','HorizontalAlignment','center','VerticalAlignment','middle','Clipping','off');
 text(a,deg2rad(136),365,'279.3','Color',[.15 .15 .15],'FontSize',8,'FontName','Times New Roman','HorizontalAlignment','center','VerticalAlignment','middle','Clipping','off');
legend(a,{'45° weak sector','225° weak sector'},'Location','northoutside','NumColumns',2,'Box','off','FontSize',8);annotation(f,'textbox',[.10 .91 .04 .04],'String','(a)','EdgeColor','none','FontName','Times New Roman','FontSize',9,'FontWeight','bold');annotation(f,'textbox',[.09 .49 .37 .05],'String','Azimuth (deg), commanded axial force (kN)','EdgeColor','none','FontName','Times New Roman','FontSize',8,'HorizontalAlignment','center');
a=axes(f,'Position',[.61 .58 .34 .30]);hold(a,'on');
for k=1:2,ori=[45 225];z=sortrows(T(T.group=="main"&T.orientation_deg==ori(k),:),'angle_deg');plot(a,z.angle_deg,z.saved_axial_minus_command_N/1000,'LineStyle',sty{k},'Marker',mk{k},'Color',cs(k,:));end
xticks(a,0:90:360);xlim(a,[0 360]);ylim(a,[-3.1 -1]);xlabel(a,'Main-bolt azimuth (deg)');ylabel(a,'Retained force minus command (kN)');tag(a,'b');
for az=[7.5,232.5]
                    xline(a,az,':','Color',[.34 .44 .50],'HandleVisibility','off','LineWidth',.7);
                    label='16'; if az>100,label='04';end
                    text(a,az+18,-2.12,label,'FontName','Times New Roman','Color',[0 89 163]/255,'FontWeight','bold','FontSize',8)
                end

a=axes(f,'Position',[.12 .13 .34 .29]);z=H(H.group=="main",:);hold(a,'on');for k=1:height(z),plot(a,[0 z.saved_delta_N(k)/1000],[k k],'-','Color',blue,'LineWidth',.85);end;plot(a,z.saved_delta_N/1000,z.rank,'o','LineStyle','none','Color',blue,'MarkerFaceColor','w');xline(a,0,':','LineWidth',.65,'Color',gray);set(a,'YDir','reverse');yticks(a,[1 6 12 18 24]);ylim(a,[.4 24.6]);xlabel(a,'225° minus 45° sorted force (kN)');ylabel(a,'Main-bolt force rank');tag(a,'c');
a=axes(f,'Position',[.62 .13 .33 .29]);z=H(H.group=="side",:);v=unique(z.saved_delta_N);n=arrayfun(@(x)sum(z.saved_delta_N==x),v);bar(a,v,n,.7,'FaceColor',gray,'EdgeColor','none');xticks(a,v);xticklabels(a,compose('%.4f',v));xtickangle(a,35);xlabel(a,'225° minus 45° sorted force (N)');ylabel(a,'Side-bolt ranks');tag(a,'d');
for aa=reshape(findall(f,'Type','axes'),1,[]),aa.FontName='Times New Roman';aa.FontSize=8;aa.LabelFontSizeMultiplier=1;aa.XLabel.FontSize=8;aa.YLabel.FontSize=8;aa.LineWidth=.65;aa.TickDir='out';box(aa,'off');end
fatigue.export_figure(f,out,'F35_nominal_and_retained_preload');close(f);
T=table(v,n,'VariableNames',{'sorted_delta_N','rank_count'});fatigue.writecsvfull(T,fullfile(out,'F35_side_rank_discrete_distribution.csv'));
end
function tag(a,c),text(a,0,1.035,['(' c ')'],'Units','normalized','VerticalAlignment','bottom','FontName','Times New Roman','FontSize',9,'FontWeight','bold','BackgroundColor','w','Margin',.3,'Tag','PanelLabel');end
