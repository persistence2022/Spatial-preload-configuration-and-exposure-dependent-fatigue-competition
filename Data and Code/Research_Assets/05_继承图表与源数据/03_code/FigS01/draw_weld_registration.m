function draw_weld_registration()
                                                                           
here=fileparts(mfilename('fullpath'));
d=jsondecode(fileread(fullfile(here,'registered_weld_geometry_plot_data.json')));
assert(numel(d.stations)==1436 && numel(d.hotspots)==48);
xyz=vertcat(d.stations.toe_xyz_mm);
xyz=reshape(xyz,3,[]).';
eligible=[d.stations.DNV_eligible].';
isDB=strcmp({d.stations.family},'DB').';
assert(sum(eligible)==1396 && sum([d.stations.IIW_eligible])==1412);
font='Times New Roman'; ink=[.13 .16 .19];
green=[.02 .46 .36]; grey=[.38 .43 .46];
pale=[.43 .65 .58]; gridcolor=[.76 .80 .79];
assert(any(strcmp(listfonts,font)));
f=figure('Visible','off','Color','white','Units','centimeters',...
    'Position',[2 2 17.8 13.4],'Renderer','painters','Resize','off');
set(f,'PaperUnits','centimeters','PaperSize',[17.8 13.4],...
    'PaperPosition',[0 0 17.8 13.4],'InvertHardcopy','off');
axesPositions=[.115 .564 .344 .309; .603 .564 .344 .309; ...
               .115 .113 .344 .309; .603 .113 .344 .309];
coordinateNames={'\itx\rm (m)','\ity\rm (m)','\itz\rm (m)'};
directions=[1 2;1 3;2 3];
for j=1:3
    ax=paperAxes(f,axesPositions(j,:),font,ink);
    ax.Tag=sprintf('projection_%d',j);
    k=directions(j,:);
    views=xyz(:,k)/1000;
    use={isDB & eligible, ~isDB & eligible, ~eligible};
    marks={'o','d','x'}; colors={green,pale,grey}; fills={green,'none','none'};
    sizes=[2.15 2.65 2.85];
    for p=1:3
        plot(ax,views(use{p},1),views(use{p},2),marks{p},'LineStyle','none',...
            'MarkerSize',sizes(p),'MarkerEdgeColor',colors{p},'MarkerFaceColor',fills{p},...
            'LineWidth',.65,'Tag',sprintf('stations_%d_%d',j,p),...
            'UserData',find(use{p}));
    end
    axis(ax,'equal');
    xlim(ax,[-.13 1.90]);
    ax.XTick=[0 .5 1 1.5];
    if j==1
        ylim(ax,[-.13 1.90]); ax.YTick=[0 .5 1 1.5];
    else
        ylim(ax,[-1.90 1.90]); ax.YTick=[-1.5 -.75 0 .75 1.5];
    end
    xlabel(ax,coordinateNames{k(1)});
    ylabel(ax,coordinateNames{k(2)});
end

                                                                            
a=paperAxes(f,axesPositions(4,:),font,ink);
a.Tag='sampling_example';
e=d.example;
toe=reshape(e.toe_xyz_mm,1,[]);
profile=reshape(vertcat(e.toe_track_xyz_mm),size(e.toe_track_xyz_mm));
targets=vertcat(e.targets.target_xyz_mm);
targets=reshape(targets,3,[]).';
assert(all(profile(:,1)==toe(1)) && all(targets(:,1)==toe(1)));
delta=targets(:,2:3)-toe(2:3);
track=profile(:,2:3)-toe(2:3);
plot(a,track(:,1),track(:,2),'-','Color',gridcolor,'LineWidth',.8,'HandleVisibility','off');
plot(a,track(:,1),track(:,2),'o','Color',pale,'MarkerFaceColor','w',...
    'MarkerSize',3.5,'LineWidth',.7,'LineStyle','none','Tag','example_track');
plot(a,0,0,'o','Color',green,'MarkerFaceColor',green,'MarkerSize',5.1,...
    'LineWidth',.85,'LineStyle','none','Tag','actual_toe');
plot(a,[0 delta(end,1)],[0 delta(end,2)],'--','Color',grey,'LineWidth',.72);
fractions=[e.targets.fraction_t].';
symbol={'^','s','^','s'};
for k=1:numel(fractions)
    isDNV=ismember(fractions(k),[.5 1.5]);
    fill='w'; if isDNV, fill=green; end
    plot(a,delta(k,1),delta(k,2),symbol{k},'Color',green,'MarkerFaceColor',fill,...
        'LineStyle','none','MarkerSize',4.7,'LineWidth',.9,'Tag',sprintf('target_%d',k));
end
axis(a,'equal');
xlim(a,[-40 18]); ylim(a,[-11 37]);
a.XTick=[-30 -20 -10 0 10]; a.YTick=[-10 0 10 20 30];
xlabel(a,'\ity\rm - \ity\rm_0 (mm)'); ylabel(a,'\itz\rm - \itz\rm_0 (mm)');
labelPositions=[-1 8;-22 3;-15 23;-31 33];
for k=1:numel(fractions)
    xy=labelPositions(k,:);
    plot(a,[delta(k,1),xy(1)],[delta(k,2),xy(2)],'-',...
        'Color',gridcolor,'LineWidth',.6,'HandleVisibility','off');
    text(a,xy(1),xy(2),sprintf('%.1f\\itt',fractions(k)),...
        'HorizontalAlignment','left','FontSize',8,'FontName',font,'Color',ink);
end
text(a,1,-3,'Toe','FontSize',8,'FontName',font,'Color',ink);

key=axes(f,'Position',[.16 .924 .72 .042],'Visible','off','XLim',[0 10],'YLim',[0 1]);
hold(key,'on');
legendMark(key,.55,'o',green,green,'DB family',font,ink);
legendMark(key,3.25,'d',pale,'none','TC family',font,ink);
legendMark(key,5.95,'x',grey,'none','Outside DNV sampling support',font,ink);
drawnow;
for k=1:4
    aPos=axesPositions(k,:);
    id=sprintf('(%c)',char('a'+k-1));
    annotation(f,'textbox',[aPos(1)-.035,aPos(2)+aPos(4)+.008,.045,.032],...
        'String',id,'Tag',id,'Margin',0,'EdgeColor','none','FontName',font,...
        'FontSize',10,'FontWeight','bold','Color',ink);
end
annotation(f,'rectangle',[.001 .001 .998 .998],'EdgeColor','white','LineWidth',.6);
stem=fullfile(here,'FigS1_registered_weld_toes_and_read_points');
savefig(f,[stem '.fig'],'compact');
print(f,[stem '.svg'],'-dsvg','-painters');
exportgraphics(f,[stem '.pdf'],'ContentType','vector','BackgroundColor','white');
print(f,[stem '.png'],'-dpng','-r600','-painters');
close(f);

g=openfig([stem '.fig'],'invisible');
cleanup=onCleanup(@()close(g)); %#ok<NASGU>
for j=1:3
    k=directions(j,:);
    ax=findall(g,'Tag',sprintf('projection_%d',j));
    assert(isscalar(ax) && ax.FontSize==8 && isempty(ax.Title.String));
    seen=[];
    for p=1:3
        h=findall(g,'Tag',sprintf('stations_%d_%d',j,p));
        rows=h.UserData;
        assert(isequal(h.XData(:),xyz(rows,k(1))/1000) && ...
               isequal(h.YData(:),xyz(rows,k(2))/1000));
        seen=[seen; rows(:)]; %#ok<AGROW>
    end
    assert(isequal(sort(seen),(1:1436).'));
end
for k=1:4
    h=findall(g,'Tag',sprintf('target_%d',k));
    assert(isscalar(h) && isequal([h.XData h.YData],delta(k,:)));
    p=findall(g,'Tag',sprintf('(%c)',char('a'+k-1)));
    assert(isscalar(p) && p.FontSize==10 && strcmp(p.FontWeight,'bold'));
end
w=findall(g,'Tag','example_track');
assert(isequal(w.XData(:),track(:,1)) && isequal(w.YData(:),track(:,2)));
report=struct('MATLAB_release',version('-release'),'weld_toe_locations',48,...
    'geometry_stations',1436,'DNV_eligible_station_pairs',1396,'IIW_eligible_station_pairs',1412,...
    'exact_projected_native_coordinates_reopened',3*1436*2,...
    'exact_example_readpoint_coordinates_reopened',8,'png_dpi',600,...
    'canvas_mm',[178 134],'new_FE',false,'ODB_or_FIL_access',false);
file=fopen(fullfile(here,'registered_weld_graphics_readback.json'),'w','n','UTF-8');
assert(file>0);
fprintf(file,'%s\n',jsonencode(report,'PrettyPrint',true)); fclose(file);
fprintf('S1_WELD_REGISTRATION_OK 48 locations / 1436 stations / four exact example read points\n');
end

function a=paperAxes(f,pos,font,ink)
a=axes(f,'Units','normalized','Position',pos,'FontName',font,'FontSize',8,...
    'LineWidth',.65,'TickDir','out','XColor',ink,'YColor',ink,'Box','off',...
    'LabelFontSizeMultiplier',1);
hold(a,'on');
end

function legendMark(ax,x,mark,clr,fill,label,font,ink)
plot(ax,x,.5,mark,'Color',clr,'MarkerFaceColor',fill,...
    'MarkerSize',4,'LineWidth',.8,'LineStyle','none');
text(ax,x+.21,.5,label,'FontName',font,'FontSize',8,'Color',ink);
end
