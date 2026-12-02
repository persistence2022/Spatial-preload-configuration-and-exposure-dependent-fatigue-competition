function draw_Ff_preload_factorial_R2024b
                                                                             
assert(strcmp(version('-release'), '2024b'), 'Use MATLAB R2024b for native figure export.');
out = fileparts(mfilename('fullpath'));
stage = fileparts(fileparts(out));
sources = fullfile(stage, '04_结果', 'numerical_sensitivity');
factorial = fullfile(sources, 'Ff_preload_factorial_20261029', 'primary13.csv');
fixed = fullfile(sources, 'low_preload_Ff_matched_20261029', 'control_cycle_details.csv');
E = readtable(factorial, 'TextType', 'string', 'VariableNamingRule', 'preserve');
C = readtable(fixed, 'TextType', 'string', 'VariableNamingRule', 'preserve');
assert(height(E)==13 && all(E{:,4:6}>0,"all") && all(E.D_L0>0));
assert(all(abs(E.I_low_minus_high - (log(E.D_L1./E.D_L0) - log(E.D_H1./E.D_H0))) < 1e-13));
C = C(C.curve=="EC3", :);
assert(height(C)==8 && all(C.Count == 0.5) && all(C.slope == 3));
assert(all(C.signed_cutoff_margin_MPa>0) && all(C.signed_knee_margin_MPa>0));
assert(all(C.bolt_id(C.population=="main")=="main_03") && ...
       all(C.bolt_id(C.population=="side")=="side_59"));
assert(all(C.element(C.population=="main")==30) && all(C.integration_point==1));
assert(all(C.element(C.population=="side")==590) && ...
       all(C.angle_deg(C.population=="main")==-175) && ...
       all(C.angle_deg(C.population=="side")==57.5));

font = 'Times New Roman';
assert(any(strcmpi(listfonts, font)), 'Required figure font unavailable.');
blue = [0 .35 .64];
gray = [.38 .43 .46];
green = [.02 .46 .36];
black = [.14 .15 .17];
width = 18; heightCm = 14;
fig = figure('Visible','off','Color','w','Units','centimeters',...
    'Position',[2 2 width heightCm],'Renderer','painters','InvertHardcopy','off',...
    'DefaultAxesFontName',font,'DefaultAxesFontSize',8,...
    'DefaultTextFontName',font,'DefaultTextFontSize',8,...
    'DefaultLegendFontName',font,'DefaultLegendFontSize',8);
cleanup = onCleanup(@() close(fig)); %#ok<NASGU>
set(fig,'PaperUnits','centimeters','PaperSize',[width heightCm],...
    'PaperPositionMode','manual','PaperPosition',[0 0 width heightCm]);
axA = frame(fig, [.115 .575 .335 .29], '(a)', -.25, 1.21);
axB = frame(fig, [.648 .558 .303 .335], '(b)', -.38, 1.10);
axC = frame(fig, [.178 .13 .272 .283], '(c)', -.54, 1.10);
axD = frame(fig, [.648 .13 .303 .283], '(d)', -.38, 1.10);

                                                   
groups = ["main","side"];
colors = [blue;gray];
h = gobjects(2,1);
for k=1:2
    z = E(E.population==groups(k) & E.resistance=="EC3",:);
    assert(height(z)==1);
    h(k) = plot(axA,[1 2],[z.D_L0 z.D_L1],'-o',...
        'Color',colors(k,:),'MarkerFaceColor',colors(k,:),'MarkerSize',4,'LineWidth',1.0);
    plot(axA,[3 4],[z.D_H0 z.D_H1],'-o',...
        'Color',colors(k,:),'MarkerFaceColor','w','MarkerSize',4,'LineWidth',1.0);
end
set(axA,'YScale','log','XLim',[.72 4.27], 'YLim',[2e-8 9e-5],...
    'XTick',1:4,'XTickLabel',{'0.005','0.001','0.005','0.001'},...
    'YTick',[1e-7 1e-6 1e-5], 'YGrid','on', 'YMinorGrid','off', 'YMinorTick','off');
xline(axA,2.5,':','Color',[.66 .69 .71],'LineWidth',.65);
text(axA,1.5,5.0e-5,'r = 0.30','HorizontalAlignment','center','Color',black);
text(axA,3.5,5.0e-5,'r = 1.00','HorizontalAlignment','center','Color',black);
xlabel(axA,'Slip tolerance ratio, F_{f}');
ylabel(axA,'EC3 damage envelope, D');
lgA = legend(axA,h,{'Main bolts','Side bolts'},'Orientation','horizontal','Box','off','AutoUpdate','off');
lgA.FontName = font; lgA.FontSize = 8;
lgA.Units = 'normalized'; lgA.Position = [.135 .886 .287 .028];

                                                                       
boltGroups = ["main","side","all96"];
resistance = ["EC3","F1","W3"];
boltLabels = {'Main EC3','Main F1','Main W3','Side EC3','Side F1','Side W3',...
              'All 96 EC3','All 96 F1','All 96 W3'};
rows = [9 8 7 5.8 4.8 3.8 2.6 1.6 .6];
boltColors = [blue; gray; black];
xline(axB,0,':','Color',[.60 .62 .64],'LineWidth',.7);
yline(axB,[6.4 3.2],':','Color',[.79 .81 .83],'LineWidth',.55);
for g=1:3
    for k=1:3
        z = E(E.population==boltGroups(g) & E.resistance==resistance(k),:);
        assert(height(z)==1);
        y = rows(3*(g-1)+k);
        plot(axB,z.I_low_minus_high,y,'o','Color',boltColors(g,:),...
            'MarkerFaceColor',boltColors(g,:),'MarkerSize',4.2,'LineWidth',.85);
    end
end
set(axB,'XLim',[-.12 2.32],'YLim',[.05 9.58],...
    'XTick',[0 .5 1 1.5 2], 'YTick',fliplr(rows), 'YTickLabel',fliplr(boltLabels));
xlabel(axB,'Bolt-envelope interaction, I');

                                                                 
weld = ["weld_DNV_sector","weld_DNV_normal","weld_IIW_sector","weld_IIW_normal"];
labels = {'DNV sector','DNV normal','IIW sector','IIW normal'};
xline(axC,0,':','Color',[.60 .62 .64],'LineWidth',.7);
for k=1:4
    z = E(E.population==weld(k),:);
    assert(height(z)==1);
    plot(axC,z.I_low_minus_high,5-k,'s','Color',green,...
        'MarkerFaceColor',green,'MarkerSize',4.2,'LineWidth',.85);
end
set(axC,'XLim',[-.0025 .054],'YLim',[.55 4.45], 'XTick',0:.01:.05,...
    'YTick',1:4,'YTickLabel',fliplr(labels)); xtickformat(axC,'%.2f');
xlabel(axC,'Weld-envelope interaction, I');

                                                                  
conditions = ["L0","L1"];
for k=1:2
    for j=1:2
        y = zeros(1,2);
        for u=1:2
            z = C(C.population==groups(k) & C.("case")==conditions(u) & C.cycle_row==j,:);
            assert(height(z)==1);
            y(u) = z.Range_JSON_MPa;
        end
        x = j+[-.095 .095];
        plot(axD,x,y,'-','Color',colors(k,:),'LineWidth',.9);
        plot(axD,x(1),y(1),'o','Color',colors(k,:),'MarkerFaceColor','w','MarkerSize',4.2);
        plot(axD,x(2),y(2),'o','Color',colors(k,:),'MarkerFaceColor',colors(k,:),'MarkerSize',4.2);
    end
end
set(axD,'XLim',[.63 2.37],'YLim',[32 177],'XTick',[1 2],...
    'XTickLabel',{'P_1 to N','N to P_2'},'YTick',[40 80 120 160],'YGrid','on');
xlabel(axD,'Half-cycle endpoints at r = 0.30');
ylabel(axD,'EC3 stress range (MPa)');
h0 = plot(axD,NaN,NaN,'o','Color',black,'MarkerFaceColor','w','MarkerSize',4.2);
h1 = plot(axD,NaN,NaN,'o','Color',black,'MarkerFaceColor',black,'MarkerSize',4.2);
lgD = legend(axD,[h0 h1],{'F_{f} = 0.005','F_{f} = 0.001'},...
        'Orientation','horizontal','Box','off','AutoUpdate','off');
lgD.FontName = font; lgD.FontSize = 8;
lgD.Units = 'normalized'; lgD.Position = [.651 .434 .289 .029];

drawnow;
base = fullfile(out,'Ff_preload_factorial_and_fixed_points');
for ext = [".fig",".svg",".pdf",".png"]
    assert(~isfile(base+ext),'Output already exists. Use a fresh export folder.');
end
savefig(fig,base+".fig");
print(fig,char(base+".svg"),'-dsvg','-painters');
                                                                             
paperBorder = annotation(fig,'rectangle',[.001 .001 .998 .998],...
    'EdgeColor',[1 1 1],'FaceColor','none','LineWidth',.1);
exportgraphics(fig,char(base+".pdf"),'ContentType','vector','BackgroundColor','white');
delete(paperBorder);
print(fig,char(base+".png"),'-dpng','-r300');
opened = openfig(base+".fig",'invisible');
closeOpened = onCleanup(@() close(opened)); %#ok<NASGU>
axesList = findobj(opened,'Type','axes');
assert(numel(axesList)==4 && all(strcmp({axesList.FontName},font)) && all([axesList.FontSize]==8));
assert(all(arrayfun(@(a) strlength(string(a.Title.String))==0,axesList)));
assert(all(arrayfun(@(a) a.XLabel.FontSize==8 && a.YLabel.FontSize==8,axesList)));
assert(all(arrayfun(@(a) a.FontSize==8,findobj(opened,'Type','legend'))));
labels = findobj(opened,'Type','text','FontWeight','bold','FontSize',10);
assert(numel(labels)==4 && isequal(sort(string({labels.String})),["(a)","(b)","(c)","(d)"]));
for a = axesList'
    lines = findobj(a,'Type','line');
    assert(~isempty(lines) && all(arrayfun(@(item) isnumeric(item.XData) && isnumeric(item.YData),lines)));
end
first = findobj(opened,'Type','line','-and','MarkerFaceColor',blue);
assert(~isempty(first));
old = first(1).YData;
first(1).YData = old*1.01;
assert(isequal(first(1).YData,old*1.01));
first(1).YData = old;
fprintf('R%s, four editable axes, 13 envelope contrasts and 8 stored EC3 half-cycle ranges.\n',version('-release'));
end

function ax = frame(fig, position, letter, offset, letterY)
ax = axes(fig,'Position',position,'Box','off','TickDir','out','LineWidth',.6,...
    'FontName','Times New Roman','FontSize',8,'LabelFontSizeMultiplier',1,'TitleFontSizeMultiplier',1,...
    'XColor',[.15 .16 .17],'YColor',[.15 .16 .17],'GridColor',[.73 .75 .77],...
    'GridAlpha',.35,'Layer','top');
hold(ax,'on');
text(ax,offset,letterY,letter,'Units','normalized','FontWeight','bold',...
    'FontSize',10,'Color','k','Clipping','off','Interpreter','none');
end
