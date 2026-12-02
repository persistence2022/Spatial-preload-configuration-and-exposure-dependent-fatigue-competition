function draw_two_saved_figures()
here = fileparts(mfilename('fullpath'));
p = fullfile(here,'source_data');
g = jsondecode(fileread(fullfile(p,'G04_plot_words.json')));
drawG04(here,g);
drawDN63(here,p);
end

function drawG04(here,g)
assert(numel(g.method_id)==2778 && isequal(g.method_id(:),(0:2777)'));
assert(sum(g.display_family==1)==1386 && sum(g.display_family==2)==1392);
yRange = fromWords(g.range_words);
yDamage = fromWords(g.damage_words);
assert(sum(yRange==0)==4 && sum(yDamage==0)==1);
assert(all(yRange<1 & yDamage<1));
f = canvas(18,9);
ax = [plotAxes(f,[.10 .19 .373 .65]),plotAxes(f,[.59 .19 .373 .65])];
data = {yRange,yDamage};
labels = {'Stress range difference / limit','Total damage difference / limit'};
tick = {(0:3)*1e-5,(0:3)*1e-4};
tickText = {{'0','0.00001','0.00002','0.00003'},{'0','0.0001','0.0002','0.0003'}};
ceiling = [4e-5,3.8e-4];
color = [.02 .45 .35;.34 .63 .53];
mk = {'o','^'};
for i=1:2
    a=ax(i);
    for j=1:2
        take = g.display_family==j;
        plot(a,g.method_id(take),data{i}(take),'LineStyle','none','Marker',mk{j},...
            'MarkerSize',1.35,'MarkerFaceColor',color(j,:),'MarkerEdgeColor','none',...
            'Tag',sprintf('g04_%d_family_%d',i,j));
    end
    xlim(a,[-25 2801]);
    ylim(a,[-.02*ceiling(i) ceiling(i)]);
    xticks(a,0:500:2500);
    a.YTick=tick{i};
    a.YTickLabel=tickText{i};
    a.YAxis.Exponent=0;
    xlabel(a,'Registered method index','Interpreter','none');
    ylabel(a,labels{i},'Interpreter','none');
    panel(a,i);
end
h = [tagged(f,'g04_1_family_1'),tagged(f,'g04_1_family_2')];
l = legend(ax(1),h,{'IIW, 0.4t / 1.0t','DNV A, 0.5t / 1.5t'},...
    'FontSize',8,'Location','southoutside','Orientation','horizontal','Box','off','AutoUpdate','off');
l.Units='normalized';
l.Position=[.28 .040 .42 .07];
for i=1:2
    ax(i).Position=[.10+.49*(i-1) .23 .373 .61];
end
saveAll(f,fullfile(here,'Fig_same51_independent_refinement'));
q = openfig(fullfile(here,'Fig_same51_independent_refinement.fig'),'invisible');
for i=1:2
    for j=1:2
        a = tagged(q,sprintf('g04_%d_family_%d',i,j));
        take = g.display_family==j;
        assert(sameWords(a.XData,g.method_id(take)) && sameWords(a.YData,data{i}(take)));
    end
end
assertFormat(q);
close(q);
saveJson(fullfile(here,'G04_native_word_readback.json'),struct('rows',2778,...
    'curve_Y_words_verified',5556,'curve_X_words_verified',5556,...
    'zero_range_rows',sum(yRange==0),'zero_damage_rows',sum(yDamage==0),...
    'largest_range_to_limit',max(yRange),'largest_damage_to_limit',max(yDamage),...
    'figure_title_present',false,'new_FE',false));
end

function drawDN63(here,p)
oldFile = fullfile(p,'Fig_DN63_paired_capacity.fig');
data = load(fullfile(p,'Fig_DN63_paired_capacity_data.mat'),'xs','ys','P','v');
original = openfig(oldFile,'invisible');
x = cell(1,4); y = x;
for j=1:4
    h = tagged(original,sprintf('curve%d',j));
    x{j}=h.XData;
    y{j}=h.YData;
    assert(numel(x{j})==21 && sameWords(x{j},data.xs{j}) && sameWords(y{j},data.ys{j}));
end
P = zeros(3);
for j=1:3
    for k=1:3
        originalCell = tagged(original,sprintf('cell%d%d',j,k));
        P(j,k)=originalCell.UserData;
    end
end
assert(sameWords(P,data.P));
peak = tagged(original,'gridmax');
peakXY = [peak.XData peak.YData];
assert(isequal(peakXY(1),.025) && sameWords(peakXY(2),y{2}(2)));
close(original);

f = canvas(18,13.9);
a = plotAxes(f,[.115 .603 .827 .282]);
clrs = [.02 .38 .29;.02 .38 .29;.33 .63 .49;.33 .63 .49];
styles = {'-','--','-','--'};
marks = {'o','s','^','d'};
curves = gobjects(1,4);
for j=1:4
    curves(j) = plot(a,x{j},y{j},'LineStyle',styles{j},'Marker',marks{j},...
        'MarkerIndices',1:2:numel(x{j}),'MarkerSize',3,'Color',clrs(j,:),...
        'LineWidth',.9,'Tag',sprintf('curve%d',j));
end
plot(a,peakXY(1),peakXY(2),'o','MarkerSize',6,'Color',clrs(2,:),...
    'MarkerFaceColor',[1 1 1],'LineWidth',1.05,'Tag','gridmax');
xlim(a,[-.007 .505]); ylim(a,[-.006 .39]);
xticks(a,0:.1:.5); yticks(a,0:.1:.3);
xlabel(a,'Assumed capacity coefficient of variation');
ylabel(a,'Control-switch probability (%)');
panel(a,1);
l=legend(a,curves,{'DNV sector','DNV normal','IIW sector','IIW normal'},...
    'NumColumns',4,'Orientation','horizontal','Box','off','AutoUpdate','off','FontSize',8);
l.Units='normalized';
l.Position=[.18 .920 .70 .042];
a.Position=[.115 .603 .827 .282];

b = plotAxes(f,[.260 .123 .56 .320]);
b.YGrid='off'; b.YDir='reverse'; b.TickLength=[0 0];
set(b,'XLim',[.5 3.5],'YLim',[.5 3.5],'XTick',1:3,'YTick',1:3,...
    'XTickLabel',{'Main','Side','Weld'},'YTickLabel',{'Main','Side','Weld'});
xlabel(b,'Cycle 2 controlling group');
ylabel(b,'Cycle 1 controlling group');
panel(b,2);
groupColors = [0 .35 .64;.38 .43 .46;.02 .46 .36];
background = [.965 .973 .975];
for j=1:3
    for k=1:3
        edge=[.76 .79 .81];
        face=background;
        width=.55;
        if j==k
            tone=min(1,P(j,k)/.60)*.32;
            face=(1-tone)*background+tone*groupColors(j,:);
        end
        if j==3 && k==2
            edge=groupColors(2,:);
            width=1.15;
        end
        patch(b,[k-.46 k+.46 k+.46 k-.46],[j-.46 j-.46 j+.46 j+.46],face,...
            'EdgeColor',edge,'LineWidth',width,'Tag',sprintf('cell%d%d',j,k),'UserData',P(j,k));
        value=100*P(j,k);
        if value==0
            label='0';
        elseif value<.001
            label=sprintf('%.2e',value);
        else
            label=sprintf('%.4f',value);
        end
        text(b,k,j,label,'HorizontalAlignment','center','FontSize',8,...
            'FontName','Times New Roman','Interpreter','none','Tag',sprintf('text%d%d',j,k));
    end
end
saveAll(f,fullfile(here,'Fig_DN63_two_finite_cycles'));
q=openfig(fullfile(here,'Fig_DN63_two_finite_cycles.fig'),'invisible');
for j=1:4
    h=tagged(q,sprintf('curve%d',j));
    assert(sameWords(h.XData,x{j}) && sameWords(h.YData,y{j}));
end
for j=1:3
    for k=1:3
        h=tagged(q,sprintf('cell%d%d',j,k));
        assert(sameWords(h.UserData,P(j,k)));
    end
end
m=tagged(q,'gridmax');
assert(sameWords([m.XData m.YData],peakXY));
assertFormat(q);
close(q);
saveJson(fullfile(here,'DN63_native_word_readback.json'),struct('original_curve_X_words_verified',84,...
    'original_curve_Y_words_verified',84,'joint_cells_verified',9,...
    'marked_point_words_verified',2,'marked_point_CV',peakXY(1),'marked_probability_percent',peakXY(2),...
    'weld_to_side_probability_percent',100*P(3,2),'figure_title_present',false,...
    'shared_capacity_within_the_two_finite_cycles',true,'new_FE',false));
end

function f=canvas(w,h)
f=figure('Visible','off','Color','w','Units','centimeters','Position',[0 0 w h],...
    'PaperUnits','centimeters','PaperSize',[w h],'PaperPosition',[0 0 w h],...
    'Renderer','painters');
end

function a=plotAxes(f,place)
a=axes(f,'Units','normalized','Position',place,'FontName','Times New Roman',...
    'FontSize',8,'Color','white','XColor',[.10 .14 .18],'YColor',[.10 .14 .18],...
    'TickDir','out','TickLabelInterpreter','none','Box','off','LineWidth',.55,...
    'YGrid','on','GridAlpha',.13,'Layer','bottom','LabelFontSizeMultiplier',1);
hold(a,'on');
end

function panel(ax,num)
outside = max(-.15,(.035-ax.Position(1))/ax.Position(3));
text(ax,outside,1.06,sprintf('(%s)',char(96+num)),'Units','normalized',...
    'Clipping','off','FontName','Times New Roman','FontSize',10,...
    'FontWeight','bold','HorizontalAlignment','left','Tag',sprintf('paper_panel_%d',num));
end

function saveAll(f,stem)
drawnow;
savefig(f,[stem '.fig']);
print(f,[stem '.svg'],'-dsvg','-painters');
print(f,[stem '.pdf'],'-dpdf','-painters');
print(f,[stem '.png'],'-dpng','-r320');
close(f);
end

function saveJson(p,obj)
fid=fopen(p,'w','n','UTF-8');
assert(fid>=0);
fprintf(fid,'%s\n',jsonencode(obj,PrettyPrint=true));
fclose(fid);
end

function assertFormat(fig)
assert(isempty(findall(fig,'Type','image')));
for n=1:2
    p=tagged(fig,sprintf('paper_panel_%d',n));
    assert(p.FontSize==10 && strcmp(p.FontWeight,'bold') && strcmp(p.FontName,'Times New Roman'));
end
a=findall(fig,'Type','axes');
for n=1:numel(a)
    assert(a(n).FontSize==8 && strcmp(a(n).FontName,'Times New Roman') && ...
        isempty(a(n).Title.String) && numel(a(n).YAxis)==1);
end
end

function h=tagged(fig,tag)
h=findall(fig,'Tag',tag);
assert(isscalar(h),'Plot object tag must identify exactly one object');
end

function same=sameWords(x,y)
same=isequal(num2hex(x(:)),num2hex(y(:)));
end

function v=fromWords(v)
v=hex2num(char(v));
end
