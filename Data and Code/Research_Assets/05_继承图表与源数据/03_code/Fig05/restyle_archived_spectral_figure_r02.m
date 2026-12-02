function restyle_archived_spectral_figure_r02(mode)
                                                                         
here = fileparts(mfilename('fullpath'));
stage = fileparts(fileparts(here));
if strcmp(mode,'cutoff')
    source = fullfile(stage,'05_图表','mechanics','Fig17_fixed_point_cutoff_mechanism.fig');
    data = fullfile(stage,'05_图表','mechanics','Fig17_fixed_point_cutoff_mechanism_data.mat');
    stem = 'Fig_fixed_point_cutoff';
    panelCount = 4;
    dim = [17.8 14.0];
else
    assert(strcmp(mode,'spectrum'));
    source = fullfile(stage,'05_图表','fatigue','Fig14_spectrum_weighting_and_contributions.fig');
    data = fullfile(stage,'05_图表','fatigue','Fig14_data.mat');
    stem = 'Fig_archived_spectrum_weighting';
    panelCount = 6;
    dim = [17.8 13.6];
end
fig = openfig(source,'invisible');
guard = onCleanup(@() closeIfOpen(fig)); %#ok<NASGU>
ax = originalAxes(fig,panelCount);
original = capturePayload(ax);
archived = load(data);
if strcmp(mode,'cutoff')
    nSamples = checkCutoff(ax,archived);
else
    nSamples = checkSpectrum(ax,archived);
end

set(fig,'Units','centimeters','Position',[2 2 dim],'Renderer','painters','Resize','off');
set(fig,'PaperUnits','centimeters','PaperSize',dim,'PaperPosition',[0 0 dim],...
    'InvertHardcopy','off','Color','white');
font = 'Times New Roman';
assert(any(strcmp(listfonts,font)));
layout = ax(1).Parent;
layout.Title.String = '';
layout.Padding = 'loose';
layout.TileSpacing = 'loose';
for p = 1:panelCount
    ax(p).Title.String = '';
    ax(p).Tag = sprintf('paper_panel_axes_%d',p);
    set(ax(p),'FontName',font,'FontSize',8,'LineWidth',.65,'TickDir','out',...
        'Box','off','LabelFontSizeMultiplier',1);
end

set(findall(fig,'-property','FontName'),'FontName',font);
fontObjects = findall(fig,'-property','FontSize');
for k = 1:numel(fontObjects)
    fontObjects(k).FontSize = 8;
end
widthObjects = findall(fig,'-property','LineWidth');
for k = 1:numel(widthObjects)
    widthObjects(k).LineWidth = max(.6,min(1.1,widthObjects(k).LineWidth));
end
lg = findall(fig,'Type','legend');
for k = 1:numel(lg)
    lg(k).ItemTokenSize = [14 9];
end

if strcmp(mode,'cutoff')
    applyCutoffStyle(ax);
else
    applySpectrumStyle(ax,archived);
    assert(isscalar(lg));
    lg.NumColumns = 2;
    lg.Orientation = 'horizontal';
    lg.Layout.Tile = 'north';
end
drawnow;
for p = 1:panelCount
    pos = ax(p).Position;
    label = sprintf('(%c)',char('a'+p-1));
    annotation(fig,'textbox',[pos(1) pos(2)+pos(4)+.005 .043 .031], ...
        'String',label,'Tag',label,'FontName',font,'FontSize',10,...
        'FontWeight','bold','Color',[.13 .16 .19],'EdgeColor','none','Margin',0);
end
annotation(fig,'rectangle',[.001 .001 .998 .998],'EdgeColor','white','LineWidth',.6);

out = fullfile(here,stem);
savefig(fig,[out '.fig'],'compact');
print(fig,[out '.svg'],'-dsvg','-painters');
exportgraphics(fig,[out '.pdf'],'ContentType','vector','BackgroundColor','white');
print(fig,[out '.png'],'-dpng','-r600','-painters');
close(fig);

g = openfig([out '.fig'],'invisible');
finalGuard = onCleanup(@() closeIfOpen(g)); %#ok<NASGU>
newAxes = gobjects(1,panelCount);
for p=1:panelCount
    newAxes(p) = findall(g,'Tag',sprintf('paper_panel_axes_%d',p));
    assert(newAxes(p).FontSize==8 && isempty(newAxes(p).Title.String));
    label = findall(g,'Tag',sprintf('(%c)',char('a'+p-1)));
    assert(isscalar(label) && label.FontSize==10 && strcmp(label.FontWeight,'bold'));
end
readback = capturePayload(newAxes);
assert(isequaln(original, readback), 'Plotted coordinates or numerical colour payloads changed.');
if strcmp(mode,'cutoff')
    assert(checkCutoff(newAxes,archived)==nSamples);
else
    assert(checkSpectrum(newAxes,archived)==nSamples);
end

copyfile(data,[out '_source_data.mat']);
report = struct('matlab_version',version,'matlab_release',version('-release'),...
    'panel_count',panelCount,'size_mm',10*dim,'png_dpi',600,...
    'original_and_reopened_payloads_exact',true,'numeric_payload_element_count',numericCount(readback),...
    'original_saved_bin_coordinates_verified',nSamples,...
    'original_case_motion_reconstructed',false,'new_FE',false,'new_rainflow',false);
handle = fopen([out '_readback.json'],'w','n','UTF-8');
assert(handle>0);
fprintf(handle,'%s\n',jsonencode(report,'PrettyPrint',true));
fclose(handle);
fprintf('SAVED_EVIDENCE_READBACK_OK %s: %d plotted bins\n',mode,nSamples);
end

function ax = originalAxes(fig,n)
parents = findall(fig,'Type','axes');
ax = gobjects(1,n);
for k=1:numel(parents)
    token = regexp(char(parents(k).Title.String),'^\(([a-f])\)','tokens','once');
    if ~isempty(token)
        idx = double(char(token{1})) - double('a') + 1;
        assert(idx<=n && ~isgraphics(ax(idx)));
        ax(idx) = parents(k);
    end
end
assert(all(isgraphics(ax)));
end

function result = capturePayload(ax)
result = cell(size(ax));
for p = 1:numel(ax)
    objs = allchild(ax(p));
    values = cell(size(objs));
    for j = 1:numel(objs)
        obj=objs(j);
        props = {'XData','YData','ZData','SizeData','Value'};
        if strcmp(obj.Type,'scatter') && size(obj.CData,1)>1
                                                                               
                                                         
            props{end+1} = 'CData'; %#ok<AGROW>
        end
        if isa(obj,'matlab.graphics.primitive.Rectangle')
            props{end+1} = 'Position'; %#ok<AGROW>
        end
        numeric = struct;
        for k = 1:numel(props)
            name = props{k};
            if isprop(obj,name) && isnumeric(obj.(name)) && ~isempty(obj.(name))
                numeric.(name)=obj.(name);
            end
        end
        if ~isempty(fieldnames(numeric))
            values{j}=struct('class',class(obj),'properties',numeric);
        end
    end
    result{p}=values(~cellfun(@isempty,values));
end
end

function n = numericCount(data)
n = 0;
for k=1:numel(data)
    for j=1:numel(data{k})
        vals = struct2cell(data{k}{j}.properties);
        n = n + sum(cellfun(@numel,vals));
    end
end
end

function n = checkCutoff(ax,d)
a = findall(ax(1),'Type','bar');
b = findall(ax(2),'Type','bar');
c = findall(ax(3),'Type','bar');
checkVectors(a, {d.damage(:,1)*1e6,d.damage(:,2)*1e6});
checkVectors(b, num2cell(d.growth));
checkVectors(c, {d.increment(:,1)*1e6,d.increment(:,2)*1e6});
q = d.Q;
s = findall(ax(4),'Type','scatter');
assert(numel(s)==2);
names = ["stays_zero","zero_to_positive"];
for j=1:2
    use = q.activation_class==names(j);
    h = s(arrayfun(@(x) numel(x.XData)==nnz(use),s));
    assert(isscalar(h) && isequal(h.XData(:),q.old_excursion_MPa(use)) ...
        && isequal(h.YData(:),q.new_excursion_MPa(use)));
end
thresholds = findall(ax(4),'Type','constantline');
assert(numel(thresholds)==2 && all([thresholds.Value]==d.cutoff));
n = height(q);
assert(n==1516);
end

function n = checkSpectrum(ax,d)
levels = [1 .6 .3];
scenarios = ["EC3","F1","W3"];
rules = ["actual_pm5_block","extreme_support_excursion","equal_bin","source_counts"];
branches = ["descending","ascending"];
for p=1:3
    expected = cell(1,7);
    idx=0;
    for rule=rules
        for branch=branches
            if rule=="actual_pm5_block"
                branch="actual_path";
            end
            y = zeros(3,1);
            for k=1:3
                use = d.T.retention==levels(k) & d.T.scenario==scenarios(p) & ...
                    d.T.loading_definition==rule & d.T.branch==branch;
                assert(nnz(use)==1);
                y(k)=d.T.C(use);
            end
            idx=idx+1;
            expected{idx}=y;
            if rule=="actual_pm5_block"
                break;
            end
        end
    end
    checkVectors(findall(ax(p),'Type','line'),expected);
end
n=0;
for p=4:6
    h=findall(ax(p),'Type','scatter');
    rows = (p-4)*1516 + (1:1516);
    q=d.plotData(rows,:);
    assert(isscalar(h) && isequal(h.XData(:),q.mean_Fx_kN) && ...
        isequal(h.YData(:),q.range_Fx_kN));
    n=n+height(q);
end
assert(n==3*1516);
end

function checkVectors(handles,expected)
assert(numel(handles)==numel(expected));
unused=true(size(handles));
for j=1:numel(expected)
    eq=arrayfun(@(h) isequal(h.YData(:),expected{j}(:)),handles);
    next=find(unused & eq,1);
    assert(~isempty(next));
    unused(next)=false;
end
end

function applyCutoffStyle(ax)
blue = [0 .35 .64]; blueLight = [.70 .82 .92]; grey = [.38 .43 .46];
xticklabels(ax(2),{'At {\itp}_0','Reselection','Envelope'});
for p = [1 3]
    h = findall(ax(p),'Type','bar');
    for j=1:numel(h)
                                                                            
        if p==1
            useAlternate = nnz(h(j).YData==0)==2;
        else
            useAlternate = all(h(j).YData>0);
        end
        h(j).FaceColor = blue;
        if useAlternate
            h(j).FaceColor = blueLight;
            h(j).EdgeColor = blue;
        end
    end
end
for h=reshape(findall(ax(2),'Type','bar'),1,[])
    h.FaceColor=blue;
    if h.XData==2
        h.FaceColor=grey;
    elseif h.XData==1
        h.FaceColor=blueLight;
        h.EdgeColor=blue;
    end
end
                                         
set(findall(ax(1),'Type','line'),'Color',blue);
s = findall(ax(4),'Type','scatter');
h = s(arrayfun(@(x) numel(x.XData)==21,s));
h.MarkerFaceColor=blue;
h.MarkerEdgeColor=blue;
end

function applySpectrumStyle(ax,d)
names={'EC3','F1','W3'};
for p=1:3
    ylabel(ax(p),[names{p} ' competition, \itC']);
    xlabel(ax(p),'Nominal main-bolt ratio, \itr');
end
entities={'Main bolts','Side bolts','Weld'};
for p=4:6
    t=findall(ax(p),'Type','text');
    for j=1:numel(t)
        current = string(t(j).String);
        if ~isempty(current) && startsWith(current(1),'r = 0.3')
            t(j).String=sprintf('%s\nTop 5: %.1f%%',entities{p-3},100*d.controls(p-3).top5_fraction);
        end
    end
end
end

function closeIfOpen(fig)
if isgraphics(fig), close(fig); end
end
