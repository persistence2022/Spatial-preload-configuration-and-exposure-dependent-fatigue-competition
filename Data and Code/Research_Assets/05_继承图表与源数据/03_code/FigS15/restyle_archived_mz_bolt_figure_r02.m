function restyle_archived_mz_bolt_figure_r02(mode)
                                                                          
here = fileparts(mfilename('fullpath'));
stage = fileparts(fileparts(here));
if strcmp(mode,'mz')
    sourceDir = fullfile(stage,'05_图表','Mz_two_cycles_preload31_final');
    source = fullfile(sourceDir,'Fig_Mz_preload_two_cycles.fig');
    data = fullfile(sourceDir,'Fig_Mz_preload_two_cycles_data.mat');
    stem = 'Fig_pure_Mz_two_finite_cycles';
    dim = [17.8 14.0];
    panelCount = 3;
else
    assert(strcmp(mode,'bolt'));
    sourceDir = fullfile(stage,'05_图表','fatigue');
    source = fullfile(sourceDir,'Fig08_bolt_populations_and_components.fig');
    data = fullfile(sourceDir,'prescribed_block_figure_data.mat');
    stem = 'Fig_bolt_spatial_damage_and_axial_bending';
    dim = [17.8 13.7];
    panelCount = 4;
end
f = openfig(source,'invisible');
guard = onCleanup(@() closeIfOpen(f)); %#ok<NASGU>
ax = findOriginalAxes(f,panelCount);
d = load(data);
original = payload(ax);
scientific = exactBindings(f,ax,d,mode);

font = 'Times New Roman';
assert(any(strcmp(listfonts,font)));
set(f,'Units','centimeters','Position',[2 2 dim],'Renderer','painters','Resize','off');
set(f,'PaperUnits','centimeters','PaperSize',dim,'PaperPosition',[0 0 dim],...
    'InvertHardcopy','off','Color','white');
for p=1:panelCount
    ax(p).Tag = sprintf('paper_panel_axes_%d',p);
    ax(p).Title.String = '';
    set(ax(p),'FontName',font,'FontSize',8,'LineWidth',.65,'Box','off',...
        'TickDir','out','LabelFontSizeMultiplier',1);
end
set(findall(f,'-property','FontName'),'FontName',font);
for h=reshape(findall(f,'-property','FontSize'),1,[])
    h.FontSize=8;
end
for h=reshape(findall(f,'-property','LineWidth'),1,[])
    h.LineWidth=max(.6,min(1.1,h.LineWidth));
end
for h=reshape(findall(f,'Type','legend'),1,[])
    h.ItemTokenSize=[15 9];
end
if strcmp(mode,'mz')
    styleMz(f,ax,d);
else
    ax(1).Parent.Padding='loose';
    ax(1).Parent.TileSpacing='loose';
    styleBolt(ax,d);
end
drawnow;
for p=1:panelCount
    pos = ax(p).Position;
    panelID = sprintf('(%c)',char('a'+p-1));
    annotation(f,'textbox',[pos(1) pos(2)+pos(4)+.005 .044 .032],...
        'String',panelID,'Tag',panelID,'FontName',font,'FontSize',10,...
        'FontWeight','bold','EdgeColor','none','Margin',0);
end
annotation(f,'rectangle',[.001 .001 .998 .998],'EdgeColor','white','LineWidth',.6);
out = fullfile(here,stem);
savefig(f,[out '.fig'],'compact');
print(f,[out '.svg'],'-dsvg','-painters');
exportgraphics(f,[out '.pdf'],'ContentType','vector','BackgroundColor','white');
print(f,[out '.png'],'-dpng','-r600','-painters');
close(f);

reopened = openfig([out '.fig'],'invisible');
closeFinal = onCleanup(@() closeIfOpen(reopened)); %#ok<NASGU>
newAxes=gobjects(1,panelCount);
for p=1:panelCount
    newAxes(p)=findall(reopened,'Tag',sprintf('paper_panel_axes_%d',p));
    label=findall(reopened,'Tag',sprintf('(%c)',char('a'+p-1)));
    assert(newAxes(p).FontSize==8 && isempty(newAxes(p).Title.String) && ...
        isscalar(label) && label.FontSize==10 && strcmp(label.FontWeight,'bold'));
end
assert(isequaln(original,payload(newAxes)), 'Saved graphics coordinates or counts changed.');
assert(isequal(scientific,exactBindings(reopened,newAxes,d,mode)));
copyfile(data,[out '_source_data.mat']);
report=struct('matlab_version',version,'matlab_release',version('-release'),...
    'size_mm',10*dim,'png_dpi',600,'panel_count',panelCount,'exact_archived_value_checks',scientific,...
    'original_and_reopened_payloads_exact',true,'new_FE',false,'new_rainflow',false);
fd=fopen([out '_readback.json'],'w','n','UTF-8');
assert(fd>0);
fprintf(fd,'%s\n',jsonencode(report,'PrettyPrint',true));
fclose(fd);
fprintf('ARCHIVED_FIGURE_OK %s %d panels\n',mode,panelCount);
end

function ax=findOriginalAxes(f,n)
axesList=findall(f,'Type','axes');
ax=gobjects(1,n);
for k=1:numel(axesList)
    id=regexp(char(axesList(k).Title.String),'^\(([a-d])\)','tokens','once');
    if isempty(id)
        continue;
    end
    i=double(id{1})-double('a')+1;
    assert(i<=n && ~isgraphics(ax(i)));
    ax(i)=axesList(k);
end
assert(all(isgraphics(ax)));
end

function v=payload(ax)
v=cell(size(ax));
for p=1:numel(ax)
    objects=allchild(ax(p));
    values=cell(size(objects));
    fields={'XData','YData','ZData','Value','Faces','Vertices'};
    for k=1:numel(objects)
        a=objects(k);
        nums=struct;
        for j=1:numel(fields)
            key=fields{j};
            if isprop(a,key) && isnumeric(a.(key)) && ~isempty(a.(key))
                nums.(key)=a.(key);
            end
        end
        if ~isempty(fieldnames(nums))
            values{k}=struct('type',class(a),'words',nums);
        end
    end
    v{p}=values(~cellfun(@isempty,values));
end
end

function counts=exactBindings(f,ax,d,mode)
if strcmp(mode,'mz')
    assert(isequal(num2hex(f.UserData.low),num2hex(d.lo)) && ...
           isequal(num2hex(f.UserData.high),num2hex(d.hi)));
    for k=1:numel(d.alltags)
        a=findall(f,'Tag',d.alltags{k});
        assert(isscalar(a) && isequal(num2hex(a.XData),num2hex(d.allvalues(k))));
    end
    for k=1:numel(d.barlabels)
        a=findall(f,'Tag',d.barlabels{k});
        assert(isscalar(a) && isequal(a.UserData,d.barvalues(k,:)));
    end
    counts=struct('primary_words',numel(d.lo)+numel(d.hi),...
        'damage_coordinates',numel(d.alltags),'count_category_patches',numel(d.barlabels));
    return;
end
groups=["main","side"];
keys={'azimuth_deg','bolt_index'};
ratios=[1 .6 .3];
components={'total_MPa','axial_MPa','bending_MPa'};
boltCount=0;
componentCount=0;
for p=1:2
    curves=findall(ax(p),'Type','line');
    assert(numel(curves)==3);
    for k=1:3
        q=sortrows(d.perBolt(d.perBolt.population==groups(p) & d.perBolt.retention_ratio==ratios(k),:),keys{p});
        requireCurve(curves,q.(keys{p}),q.damage_EC3);
        boltCount=boltCount+height(q);
    end
    q=d.historyTable(d.historyTable.population==groups(p),:);
    traces=findall(ax(p+2),'Type','line');
    assert(numel(traces)==3);
    for k=1:3
        requireCurve(traces,q.block_sequence,q.(components{k}));
        componentCount=componentCount+height(q);
    end
end
assert(boltCount==288);
counts=struct('per_bolt_damage_words',boltCount,'synchronous_component_words',componentCount);
end

function h=requireCurve(lines,x,y)
use=arrayfun(@(a) isequal(a.XData(:),x(:)) && isequal(a.YData(:),y(:)),lines);
h=lines(use);
assert(isscalar(h));
end

function styleMz(f,ax,d)
blue=[0 .35 .64]; grey=[.38 .43 .46]; green=[.02 .46 .36];
set(ax(1),'Position',[.116 .623 .342 .246]);
set(ax(2),'Position',[.604 .623 .358 .246]);
set(ax(3),'Position',[.199 .174 .763 .313]);
ax(1).XMinorTick='off';
ax(2).XAxis.Exponent=0;
ax(2).XTickLabel={'1.0','1.4','1.8'};
xlabel(ax(2),'Damage per finite cycle (\times10^{-6})');
xlabel(ax(1),'Damage per finite cycle, \itD');
ax(1).YLim=[.5 5.86];
ax(2).YLim=[.5 5.32];
for k=1:numel(d.alltags)
    id=d.alltags{k};
    h=findall(f,'Tag',id);
    token=regexp(id,'^D_([AB])_(\d+)_(\d)_(\d)$','tokens','once');
    assert(~isempty(token));
    row=str2double(token{2}); group=token{1}; setting=str2double(token{4});
    clr=grey;
    if strcmp(group,'B'), clr=green; elseif row<=2, clr=blue; end
    h.Color=clr;
    h.MarkerFaceColor=clr;
    h.MarkerSize=3.6;
    if setting==2
        h.MarkerFaceColor='none';
        h.MarkerSize=5.0;
    end
    h.LineWidth=.9;
end
decrease=blue; increase=[.59 .32 .65]; equal=[.35 .33 .31]; zero=[.79 .81 .82];
colors=[decrease; increase; equal; zero];
for k=1:numel(d.barlabels)
    h=findall(f,'Tag',d.barlabels{k});
    j=str2double(d.barlabels{k}(end));
    h.FaceColor=colors(j,:);
    h.EdgeColor='none';
end
legends=findall(f,'Type','legend');
for h=reshape(legends,1,[])
    labels=string(h.String);
    if any(contains(labels,'cycle 1'))
        h.Position=[.215 .923 .585 .045];
        h.Units='normalized';
    else
        h.Position=[.208 .047 .72 .042];
        h.Units='normalized';
    end
end
p=findall(ax(3),'Type','patch');
dummy=p(arrayfun(@(h) all(isnan(h.XData)),p));
assert(numel(dummy)==4);
for j=1:4, dummy(5-j).FaceColor=colors(j,:); end

for h=reshape(findall(f,'-property','String'),1,[])
    label=string(h.String);
    if isempty(label), continue; end
    if startsWith(label(1),'Pure M_z cycles:') || startsWith(label(1),'Finite pure-M_')
        delete(h);
    elseif startsWith(label(1),'Main EC3:')
        h.Position=[1.24e-10 5.54 0];
        h.String='Main EC3: \itD\rm = 0 at both settings';
    elseif startsWith(label(1),'Maximum weld-envelope change:')
        h.Position=[.83e-6 4.90 0];
        h.String='Max. change: 7.97 \times 10^{-5}%';
    end
end
yl=string(ax(3).YTickLabel);
yl=replace(yl,["Dnv","Iiw"],["DNV","IIW"]);
ax(3).YTickLabel=yl;
end

function styleBolt(ax,d)
main=[0 .35 .64]; side=[.38 .43 .46]; ink=[.13 .16 .19];
levels=[1 .6 .3];
lineStyles={'--',':','-'};
markers={'o','s','^'};
groups=["main","side"];
keys={'azimuth_deg','bolt_index'};
for p=1:2
    color=main;
    if p==2, color=side; end
    for k=1:3
        q=sortrows(d.perBolt(d.perBolt.population==groups(p) & d.perBolt.retention_ratio==levels(k),:),keys{p});
        h=requireCurve(findall(ax(p),'Type','line'),q.(keys{p}),q.damage_EC3);
        h.Color=color;
        h.Marker=markers{k};
        h.MarkerSize=3.1;
        h.MarkerFaceColor='none';
        h.LineStyle=lineStyles{k};
        h.LineWidth=.8;
        if p==2, h.LineStyle='none'; end
        if k==3, h.MarkerFaceColor=color; end
    end
    q=d.historyTable(d.historyTable.population==groups(p),:);
    lines=findall(ax(p+2),'Type','line');
    h=requireCurve(lines,q.block_sequence,q.total_MPa);
    h.Color=ink; h.LineWidth=1.05;
    h=requireCurve(lines,q.block_sequence,q.axial_MPa);
    h.Color=color; h.LineWidth=.85;
    h=requireCurve(lines,q.block_sequence,q.bending_MPa);
    h.Color=.75*color+.25; h.LineWidth=1.0;
end
ylabel(ax(1),'EC3 damage per block, main bolts');
ylabel(ax(2),'EC3 damage per block, side bolts');
xlabel(ax(1),'Main-bolt azimuth (deg)');
xlabel(ax(2),'Side-bolt identifier');
ylabel(ax(3),'Main-bolt nominal stress (MPa)');
ylabel(ax(4),'Side-bolt nominal stress (MPa)');
end

function closeIfOpen(f)
if isgraphics(f), close(f); end
end
