function draw_same_mean_spatial_preload()
                                                                       
here = fileparts(mfilename('fullpath'));
stage = fileparts(fileparts(here));
results = fullfile(stage,'04_结果','numerical_sensitivity','spatial_rotation_mean060_20261030');
cases = fullfile(stage,'03_计算与缓存','abaqus');
uniformPrimary = readJSON(fullfile(results,'uniform_to_180_primary.json'));
rotatedPrimary = readJSON(fullfile(results,'000_to_180_primary.json'));
uniformCompetition = readJSON(fullfile(results,'uniform_to_180_competition.json'));
rotatedCompetition = readJSON(fullfile(results,'000_to_180_competition.json'));
inputs45 = readJSON(fullfile(cases,'spatial000run30r2','supplemental_cases_manifest.json'));
inputs225 = readJSON(fullfile(cases,'spatial180run30','supplemental_cases_manifest.json'));

[az45, ratio45, weak45] = commands(inputs45);
[az225, ratio225, weak225] = commands(inputs225);
assert(isequal(az45,az225) && isequal([weak45 weak225],[45 225]));
assert(isequal(circshift(ratio45,12),ratio225));
ratio = [.6*ones(24,1) ratio45 ratio225];
angles = [0 weak45 weak225];

                                                                     
groups = {'main','side','all96'};
D = zeros(3,3);
for j = 1:numel(groups)
    u = findRow(uniformPrimary,'EC3','population',groups{j});
    p = findRow(rotatedPrimary,'EC3','population',groups{j});
    assert(isequal(u.D_after,p.D_after));
    D(:,j) = [u.D_before; p.D_before; u.D_after];
end
assert(isequal(D(:,3),max(D(:,1:2),[],2)));
assert(isequal(D(:,3)==D(:,1),[false; false; true]));

weldNames = {'weld_DNV_sector','weld_DNV_normal','weld_IIW_sector','weld_IIW_normal'};
Cb = zeros(3,4);
for j = 1:numel(weldNames)
    u = findRow(uniformCompetition,'W3','weld_definition',weldNames{j});
    p = findRow(rotatedCompetition,'W3','weld_definition',weldNames{j});
    assert(isequal(u.after.C_B,p.after.C_B) && isequal(u.after.control_mode,p.after.control_mode));
    values = [u.before.C_B; p.before.C_B; u.after.C_B];
    controls = string({u.before.control_mode; p.before.control_mode; u.after.control_mode});
    assert(isequal(values>0,controls=="bolt") && all(values~=0));
    Cb(:,j) = values;
end
assert(isequal(sum(Cb>0,2),[1; 0; 4]));
other = rotatedCompetition(~strcmp({rotatedCompetition.resistance},'W3'));
assert(numel(other)==8 && all(arrayfun(@(r) strcmp(r.after.control_mode,'weld'),other)));

font = 'Times New Roman';
assert(any(strcmp(listfonts,font)));
blue = [0 .35 .64]; grey = [.38 .43 .46]; green = [.02 .46 .36];
ink = [.13 .16 .19]; faint = [.81 .84 .86];
fig = figure('Visible','off','Color','white','Units','centimeters','Position',[2 2 17.8 12.0],...
    'Resize','off','Renderer','painters','Name','Same-mean spatial preload');
set(fig,'PaperUnits','centimeters','PaperSize',[17.8 12.0],...
    'PaperPosition',[0 0 17.8 12.0],'InvertHardcopy','off');

a = makeAxes(fig,[.071 .565 .879 .340],font,ink);
axis(a,'equal'); axis(a,'off');
xlim(a,[-6.1 6.1]); ylim(a,[-1.49 1.40]);
cx = [-4.00 0 4.00];
caseLabels = {'Uniform','Spatial 000','Spatial 180'};
rad = deg2rad(az45);
for j = 1:3
    plot(a,cx(j)+cos(linspace(0,2*pi,181)),sin(linspace(0,2*pi,181)),...
        'Color',faint,'LineWidth',.6,'HandleVisibility','off');
    thisRatio = ratio(:,j);
    classes = [0.3 0.6 0.7];
    markers = {'o','d','o'};
    faces = {blue,[.75 .84 .92],'white'};
    edges = {blue,blue,blue};
    for k = 1:3
        use = thisRatio==classes(k);
        if any(use)
            plot(a,cx(j)+cos(rad(use)),sin(rad(use)),markers{k},'LineStyle','none',...
                'Color',edges{k},'MarkerFaceColor',faces{k},'MarkerSize',4.65,...
                'LineWidth',.85,'Tag',sprintf('command_%d_%d',j,k),...
                'UserData',[az45(use) thisRatio(use)]);
        end
    end
    text(a,cx(j),-1.31,caseLabels{j},'HorizontalAlignment','center','FontSize',8,'FontName',font,'Color',ink);
    if j>1
        pos = [cosd(angles(j)) sind(angles(j))];
        plot(a,cx(j)+pos(1)*[0 .88],pos(2)*[0 .88],'--','Color',blue,'LineWidth',.7);
        text(a,cx(j)+pos(1)*1.35,pos(2)*1.37,sprintf('%d%s',angles(j),char(176)),...
            'HorizontalAlignment','center','FontName',font,'FontSize',8,'Color',blue);
    end
end

                                                              
key = makeAxes(fig,[.262 .903 .49 .058],font,ink);
axis(key,'off');
xlim(key,[0 10]); ylim(key,[0 1]);
text(key,.3,.53,'Nominal main-bolt ratio','FontName',font,'FontSize',8,'Color',ink);
markerKey(key,5.05,.53,'o',blue,blue,'0.3',font,ink);
markerKey(key,6.63,.53,'d',blue,[.75 .84 .92],'0.6',font,ink);
markerKey(key,8.21,.53,'o',blue,'white','0.7',font,ink);

b = makeAxes(fig,[.142 .146 .332 .314],font,ink);
b.Tag = 'ec3_axes';
set(b,'XScale','log','XLim',[1.9e-7 1.18e-5],'XTick',[2e-7 1e-6 1e-5],...
    'XTickLabel',{'2\times10^{-7}','10^{-6}','10^{-5}'},...
    'TickLabelInterpreter','tex','XMinorTick','off');
categories(b,caseLabels);
xlabel(b,'EC3 envelope damage, \itD');
main = plot(b,D(:,1),1:3,'o','LineStyle','none','Color',blue,...
    'MarkerFaceColor',blue,'MarkerSize',5.65,'LineWidth',.9,'Tag','damage_main');
side = plot(b,D(:,2),1:3,'s','LineStyle','none','Color',grey,...
    'MarkerFaceColor','white','MarkerSize',5.65,'LineWidth',1.0,'Tag','damage_side');
bkey = legend(b,[main side],{'Main bolts','Side bolts'},...
    'FontName',font,'FontSize',8,'Box','off','Orientation','horizontal');
set(bkey,'Units','normalized','Position',[.154 .489 .304 .045],'ItemTokenSize',[13 9]);

c = makeAxes(fig,[.642 .146 .326 .314],font,ink);
c.Tag = 'w3_axes';
set(c,'XLim',[-.51 .87],'XTick',[-.4 0 .4 .8]);
categories(c,caseLabels);
xlabel(c,'W3 competition, ln(\itD\rm_b / \itD\rm_w)');
xline(c,0,'-','LineWidth',.75,'Color',faint,'HandleVisibility','off');
text(c,-.485,.56,'Weld governs','Color',green,'FontName',font,'FontSize',8);
text(c,.087,.56,'Bolt governs','Color',ink,'FontName',font,'FontSize',8);

weldLabels = {'DNV sector','DNV normal','IIW sector','IIW normal'};
shapes = {'o','^','s','d'};
offset = [-.21 -.07 .07 .21];
wkey = gobjects(1,4);
for j = 1:4
    wkey(j) = plot(c,NaN,NaN,shapes{j},'LineStyle','none','Color',ink,...
        'MarkerFaceColor','white','MarkerSize',4.7,'LineWidth',.85);
    for k = 1:3
        clr = green;
        if Cb(k,j)>0
            if D(k,3)==D(k,1)
                clr = blue;
            else
                clr = grey;
            end
        end
        plot(c,Cb(k,j),k+offset(j),shapes{j},'LineStyle','none',...
            'Color',clr,'MarkerFaceColor',clr,'MarkerSize',5.15,'LineWidth',.85,...
            'Tag',sprintf('competition_%d_%d',k,j));
    end
end
ckey = legend(c,wkey,weldLabels,'NumColumns',2,'FontName',font,'FontSize',8,'Box','off');
set(ckey,'Units','normalized','Position',[.641 .477 .328 .072],'ItemTokenSize',[12 8]);
panel(fig,.044,.949,'(a)',font,ink);
panel(fig,.044,.516,'(b)',font,ink);
panel(fig,.544,.516,'(c)',font,ink);
annotation(fig,'rectangle',[.001 .001 .998 .998],'EdgeColor','white','LineWidth',.6);

drawnow;
base = fullfile(here,'Fig_same_mean_spatial_preload');
savefig(fig,[base '.fig'],'compact');
print(fig,[base '.svg'],'-dsvg','-painters');
exportgraphics(fig,[base '.pdf'],'ContentType','vector','BackgroundColor','white');
print(fig,[base '.png'],'-dpng','-r600','-painters');
close(fig);

                                                                     
checked = openfig([base '.fig'],'invisible');
cleanup = onCleanup(@() close(checked)); %#ok<NASGU>
for j = 1:3
    classes = [0.3 0.6 0.7];
    for k = 1:3
        use = ratio(:,j)==classes(k);
        if any(use)
            h = findobj(checked,'Tag',sprintf('command_%d_%d',j,k));
            assert(isscalar(h) && isequal(h.UserData,[az45(use) ratio(use,j)]));
            assert(isequal(h.XData(:),cx(j)+cos(rad(use))) && isequal(h.YData(:),sin(rad(use))));
        end
    end
end
assert(isequal(findobj(checked,'Tag','damage_main').XData(:),D(:,1)));
assert(isequal(findobj(checked,'Tag','damage_side').XData(:),D(:,2)));
for j = 1:4
    for k = 1:3
        h = findobj(checked,'Tag',sprintf('competition_%d_%d',k,j));
        assert(isscalar(h) && isequal(h.XData,Cb(k,j)));
    end
end
assert(strcmp(findobj(checked,'Tag','ec3_axes').FontName,font));
assert(strcmp(findobj(checked,'Tag','w3_axes').FontName,font));
for label = ["(a)" "(b)" "(c)"]
    h = findall(checked,'Tag',char(label));
    assert(isscalar(h) && h.FontSize==10 && strcmp(h.FontWeight,'bold'),char(label));
end
audit = struct('matlab_version',version,'matlab_release',version('-release'),...
    'size_mm',[178 120],'png_dpi',600,'case_order',{caseLabels},'nominal_layout_points',72,...
    'azimuth_deg',az45,'main_command_ratios',ratio,'weak_centres_deg',[weak45 weak225],...
    'damage_group_order',{groups},'saved_EC3_envelopes',D,'saved_W3_competition',Cb,...
    'weld_definition_order',{weldNames},'exact_native_damage_and_competition_values_reopened',18,...
    'same_outcome_at_180_in_both_sources',true,'finite_element_job_started',false,...
    'numerical_fatigue_recomputed',false,'physical_mechanism_inferred',false);
file = fopen(fullfile(here,'figure_data_and_word_readback.json'),'w','n','UTF-8');
assert(file>0);
fprintf(file,'%s\n',jsonencode(audit,'PrettyPrint',true));
fclose(file);
fprintf('SPATIAL_FIGURE_OK 72 command glyphs / 18 saved fatigue and competition values\n');
end

function data = readJSON(path)
data = jsondecode(fileread(path));
end

function [az, r, centre] = commands(data)
c = data.cases;
assert(isscalar(c) && c.main_ratio==.6 && c.side_ratio==1);
input = c.spatial_input_contract;
assert(input.main_count==24 && input.side_count==72 && input.main_command_total_N==13406400);
[az, sortIndex] = sort([input.command_changes.angle_deg]');
r = str2double({input.command_changes(sortIndex).ratio})';
centre = input.weak_center_deg;
assert(sum(r==.3)==6 && sum(r==.7)==18 && abs(mean(r)-.6)<1e-12);
end

function row = findRow(data, method, field, value)
i = strcmp({data.resistance},method) & arrayfun(@(r) strcmp(r.(field),value),data(:)');
assert(nnz(i)==1);
row = data(i);
end

function ax = makeAxes(fig,pos,font,ink)
ax = axes(fig,'Units','normalized','Position',pos,'FontName',font,'FontSize',8,...
    'LineWidth',.6,'TickDir','out','TickLength',[.018 .01],...
    'Box','off','XColor',ink,'YColor',ink,'LabelFontSizeMultiplier',1);
hold(ax,'on');
end

function categories(ax,names)
set(ax,'YDir','reverse','YLim',[.48 3.37],'YTick',1:3,...
    'YTickLabel',names,'TickLabelInterpreter','tex');
end

function markerKey(ax,x,y,marker,edge,fill,label,font,ink)
plot(ax,x,y,marker,'LineStyle','none','Color',edge,'MarkerFaceColor',fill,...
    'MarkerSize',4.7,'LineWidth',.85);
text(ax,x+.39,y,label,'FontName',font,'FontSize',8,'Color',ink);
end

function panel(fig,x,y,label,font,ink)
annotation(fig,'textbox',[x y .05 .04],'String',label,'FontName',font,...
    'FontSize',10,'FontWeight','bold','Color',ink,'EdgeColor','none',...
    'Margin',0,'Interpreter','none','Tag',label);
end
