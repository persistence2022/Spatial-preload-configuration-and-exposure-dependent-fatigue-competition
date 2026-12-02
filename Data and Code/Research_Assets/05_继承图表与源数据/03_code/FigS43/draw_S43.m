function draw_S43()
                                                                            
root = fileparts(mfilename('fullpath'));
inputRoot = fullfile(root,'plot_sources');
sourceFigure = fullfile(inputRoot,'native_plot_basis.fig');
sourceData = fullfile(inputRoot,'saved_source_values.mat');
donor = openfig(sourceFigure,'invisible');
releaseDonor = onCleanup(@() close(donor)); %#ok<NASGU>
d0 = load(sourceData,'D');
D = d0.D;
assert(isequal(D.origin_mm,[0 0 0]) && D.own_Step4_subtracted_for_moments);
assert(isequal(size(D.eta),[6 3]) && isequal(size(D.moment_kNm),[6 3 2]));
assert(isequal(size(D.resisting_external_kNm),[6 2]));

f = PaperFigure.create(17.1);
releaseFigure = onCleanup(@() close(f)); %#ok<NASGU>
p = PaperFigure.colors();
plots = {[.610 .635 .350 .228], [.133 .205 .358 .247], [.610 .205 .350 .247]};
keys = {{'eta_shear_zoom'}, {'moment_1_1','moment_1_2','moment_1_3','resisting_external_1'},...
    {'moment_2_1','moment_2_2','moment_2_3','resisting_external_2'}};
values = {{D.eta(:,3)*1e4},...
     {D.moment_kNm(:,1,1),D.moment_kNm(:,2,1),D.moment_kNm(:,3,1),D.resisting_external_kNm(:,1)},...
     {D.moment_kNm(:,1,2),D.moment_kNm(:,2,2),D.moment_kNm(:,3,2),D.resisting_external_kNm(:,2)}};
labels = {'Signed tangential share (10^{-4})', [char(916) 'M_x (kN·m)'], [char(916) 'M_y (kN·m)']};
points = repmat(struct('panel','','tag','','x',[],'y',[]),1,9);
plot_pos = 0;
for j=1:3
    src = findall(donor,'Type','axes','Tag',sprintf('loadpath_panel_%d',j+1));
    assert(isscalar(src));
    ax = copyobj(src,f);
    ax.Position = plots{j};
    ax.FontSize=8; ax.FontName='Times New Roman'; ax.Title.String='';
    ax.LabelFontSizeMultiplier=1; ax.TitleFontSizeMultiplier=1;
    ax.XTickLabelRotation=0;
    ax.XTickLabel={'H: P_1','H: N','H: P_2','L: P_1','L: N','L: P_2'};
    ax.XMinorTick='off'; ax.YMinorTick='off'; ax.YGrid='on';
    ax.GridColor=[.78 .81 .83]; ax.GridAlpha=.40;
    ax.XColor=p.ink; ax.YColor=p.ink;
    xlabel(ax,'','FontSize',8); ylabel(ax,labels{j},'Interpreter','tex','FontSize',8);
    text(ax,-.265,1.20,['(' char('b'+j-1) ')'],'Units','normalized',...
        'FontSize',10,'FontWeight','bold','Clipping','off','Tag','ManuscriptPanel');
    if j==1
        marks={'^'}; color=p.orange; fill={'w'};
        ax.YTick=-2:1:2;
    else
        marks={'o','s','^','d'}; color=[p.blue;p.orange;p.orange;p.ink];
        fill={'w',p.orange,'w','w'};
        if j==2
            ax.YTick=[-300 -150 0 150 300 450 600];
        else
            ax.YTick=[-200 -100 0 100 200 300];
        end
    end
    handles = gobjects(1,numel(keys{j}));
    for k=1:numel(keys{j})
        h = findall(ax,'Type','line','Tag',keys{j}{k});
        g = findall(src,'Type','line','Tag',keys{j}{k});
        assert(isscalar(h) && isscalar(g) && numel(h.YData)==6);
        assert(isequal(h.XData,g.XData) && isequal(h.YData,g.YData));
        assert(isequal(h.YData(:),values{j}{k}(:)));
        h.Color=color(k,:); h.Marker=marks{k}; h.MarkerFaceColor=fill{k};
        h.MarkerEdgeColor=color(k,:);
        h.MarkerSize=4.8; h.LineWidth=.82; handles(k)=h;
        plot_pos=plot_pos+1;
        points(plot_pos)=struct('panel',char('b'+j-1),'tag',keys{j}{k},...
            'x',h.XData(:),'y',h.YData(:));
    end
    if j==2
        lg=PaperFigure.legend(ax,handles,{'Main-bolt cuts','Normal contact',...
            'Tangential contact','Opposing applied moment'},'north',4);
        lg.Units='normalized'; lg.Position(1)=.163; lg.Position(2)=.528;
    end
end
assert(plot_pos==9);
schematic(f,p);
d=struct('points',points,'origin_mm',D.origin_mm,'peak_q',[5 -5 5 5 -5 5],...
    'nominal_preload_ratio',[1 1 1 .3 .3 .3],...
    'state_labels',{{'H: P1','H: N','H: P2','L: P1','L: N','L: P2'}},...
    'own_installation_baseline',true,'same_saved_words',true);
file=string(fullfile(root,'FigS43_upper_free_body_tangential_and_global_moments'));
PaperFigure.export(f,root,'FigS43_upper_free_body_tangential_and_global_moments',4,d);

reopened=openfig(file+".fig",'invisible');
closing = onCleanup(@() close(reopened)); %#ok<NASGU>
for k=1:numel(points)
    h=findall(reopened,'Type','line','Tag',points(k).tag);
    assert(isscalar(h) && isequal(h.XData(:),points(k).x) && isequal(h.YData(:),points(k).y));
end
assert(isempty(findall(reopened,'Tag','loadpath_panel_1')));
fprintf('All 54 native displayed coordinate pairs match donor FIG and bound source MAT.\n');
end

function schematic(f,p)
ax=PaperFigure.axes(f,[.099 .598 .400 .277],'a',-.15,1.12);
axis(ax,[0 1 0 1]); axis(ax,'off');
                                                                        
patch(ax,[.055 .945 .945 .055],[.31 .31 .91 .91],[.95 .97 .99],...
    'EdgeColor',[.58 .69 .76],'LineStyle','--','LineWidth',.7);
plot(ax,[.462 .462 .377 .177],[.84 .405 .405 .64],...
    'Color',p.gray,'LineWidth',2.4);
plot(ax,[.538 .538 .623 .823],[.84 .405 .405 .64],...
    'Color',p.gray,'LineWidth',2.4);
patch(ax,[.17 .83 .83 .17],[.342 .342 .393 .393],[.84 .88 .91],...
    'EdgeColor',p.gray,'LineWidth',.65);
plot(ax,[.17 .83],[.326 .326],'-','Color',p.orange,'LineWidth',1.3);
for x=[.26 .74]
    plot(ax,x*[1 1],[.245 .375],'-','Color',p.blue,'LineWidth',1.3);
    plot(ax,x, .352,'o','MarkerSize',3.8,'Color',p.blue,'MarkerFaceColor','w');
end
PaperFigure.dot(ax,[.177 .5 .823],[.64 .84 .64],p.ink,'o','w');
plot(ax,.5,.326,'o','Color',p.ink,'MarkerFaceColor',p.ink,'MarkerSize',3.25);
text(ax,.5,.95,'Upper free body','HorizontalAlignment','center','FontSize',8);
text(ax,.075,.757,'Port 3','HorizontalAlignment','left');
text(ax,.5,.896,'Port 1','HorizontalAlignment','center','VerticalAlignment','middle');
text(ax,.925,.757,'Port 2','HorizontalAlignment','right');
text(ax,.5,.279,'O = (0, 0, 0) mm','HorizontalAlignment','center','VerticalAlignment','top');
text(ax,.5,.153,'Main-bolt cuts and upper contact face','HorizontalAlignment','center',...
   'VerticalAlignment','top');
text(ax,.50,.035,'Schematic','HorizontalAlignment','center','Color',p.gray,'FontSize',8);
end

