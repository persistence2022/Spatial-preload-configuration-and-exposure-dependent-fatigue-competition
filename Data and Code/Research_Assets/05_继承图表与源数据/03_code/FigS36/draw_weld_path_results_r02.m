function draw_weld_path_results_r02(mode)
                                                                               
here = fileparts(mfilename('fullpath'));
stage = fileparts(fileparts(here));
legacy = fullfile(stage,'05_图表');
small = fullfile(stage,'04_结果','numerical_sensitivity','spatial_rotation_mean060_20261030');
n=0;
if strcmp(mode,'dn')
    src=fullfile(legacy,'DN63_two_cycles01','Fig_DN63_two_cycles');
    [f,axesList]=loadAxes([src '.fig'],3);
    [stem,dim,expected]=styleDn(f,axesList,load([src '_data.mat']));
    copyfile([src '_data.mat'],fullfile(here,[stem '_source_data.mat']));
elseif strcmp(mode,'gain')
    src=fullfile(legacy,'preload_pair_layout_candidate_r2_20261028','Fig_PreloadWeldDamageGain');
    [f,axesList]=loadAxes([src '.fig'],2);
    [stem,dim,expected]=styleGain(f,axesList,load([src '_data.mat']));
    copyfile([src '_data.mat'],fullfile(here,[stem '_source_data.mat']));
elseif strcmp(mode,'capacity')
    src=fullfile(legacy,'Mz_zero_active_capacity01_layout_final','Fig_Mz_zero_active_capacity');
    [f,axesList]=loadAxes([src '.fig'],3);
    [stem,dim,expected]=styleCapacity(f,axesList);
    copyfile([src '_data.mat'],fullfile(here,[stem '_source_data.mat']));
else
    switch mode
        case 'switch'
            src=fullfile(legacy,'My1516两谱格焊趾分支变化_20261114','My1516_fixed_normal_weld_station_branch_comparison.csv');
            t=readtable(src,'TextType','string');
            [f,axesList,stem,dim,n]=makeSwitch(t);
        case 'ranges'
            src=fullfile(legacy,'My1516_ON_NO02焊趾固定参考法向范围_20261113','My1516_ON_NO02_fixed_reference_weld_hotspot_normal_ranges_r02.csv');
            t=readtable(src,'TextType','string');
            [f,axesList,stem,dim,n]=makeRanges(t);
        case 'sector'
            src=fullfile(legacy,'My1516_ON_NO02焊趾规定块雨流_20261113','My1516_ON_NO02_weld_fixed_reference_sector_damage.csv');
            t=readtable(src,'TextType','string');
            [f,axesList,stem,dim,n]=makeSector(t);
        case 'zeros'
            sourceA=fullfile(small,'uniform_to_180_point_groups.json');
            sourceB=fullfile(small,'000_to_180_point_groups.json');
            [f,axesList,stem,dim,n]=makeZeros(jsondecode(fileread(sourceA)),jsondecode(fileread(sourceB)));
            copyfile(sourceA,fullfile(here,[stem '_source_uniform.json']));
            copyfile(sourceB,fullfile(here,[stem '_source_spatial.json']));
    end
    if ~strcmp(mode,'zeros')
        copyfile(src,fullfile(here,[stem '_source_data.csv']));
    end
    expected=capture(axesList);
end
cleanup=onCleanup(@()closeFigure(f)); %#ok<NASGU>
finish(f,axesList,dim);
out=fullfile(here,stem);
savefig(f,[out '.fig'],'compact');
print(f,[out '.svg'],'-dsvg','-painters');
exportgraphics(f,[out '.pdf'],'ContentType','vector','BackgroundColor','white');
print(f,[out '.png'],'-dpng','-r600','-painters');
close(f);
g=openfig([out '.fig'],'invisible');
closeFinal=onCleanup(@() closeFigure(g)); %#ok<NASGU>
ax=gobjects(size(axesList));
for k=1:numel(ax)
    ax(k)=findall(g,'Tag',sprintf('paper_axes_%d',k));
    label=findall(g,'Tag',sprintf('(%c)',char('a'+k-1)));
    assert(isscalar(label) && label.FontSize==10 && strcmp(label.FontWeight,'bold'));
    assert(ax(k).FontSize==8 && isempty(ax(k).Title.String));
end
assert(isequaln(expected,capture(ax)),'Numerical plotting objects changed');
v=capture(ax);
counts=0;
for p=1:numel(v)
    for j=1:numel(v{p})
        counts=counts+sum(cellfun(@numel,struct2cell(v{p}{j})));
    end
end
report=struct('matlab_release',version('-release'),'mode',mode,'figure_stem',stem,...
    'native_reopen_exact',true,'original_science_recomputed',false,...
    'numeric_payload_words',counts,'saved_source_rows_plotted',n,...
    'panel_count',numel(ax),'canvas_mm',dim*10,'png_dpi',600);
file=fopen([out '_readback.json'],'w','n','UTF-8');
assert(file>0);
fprintf(file,'%s\n',jsonencode(report,'PrettyPrint',true));
fclose(file);
fprintf('CLOSED_SOURCE_FIGURE_OK %s %d words\n',mode,counts);
end

function [f,a]=loadAxes(path,n)
f=openfig(path,'invisible');
list=findall(f,'Type','axes');
a=gobjects(1,n);
for j=1:numel(list)
    titleLines=string(list(j).Title.String);
    if isempty(titleLines), continue; end
    token=regexp(char(titleLines(1)),'^\(?([a-c])[\) ]','tokens','once');
    if isempty(token), continue; end
    i=double(token{1})-double('a')+1;
    assert(i<=n && ~isgraphics(a(i)));
    a(i)=list(j);
end
assert(all(isgraphics(a)));
end

function result=capture(ax)
result=cell(size(ax));
for p=1:numel(ax)
    ch=allchild(ax(p));
    all=cell(size(ch));
    for j=1:numel(ch)
        a=ch(j);
        values=struct;
        fields={'XData','YData','ZData','Value','Faces','Vertices','UserData'};
        for k=1:numel(fields)
            key=fields{k};
            if isprop(a,key) && isnumeric(a.(key)) && ~isempty(a.(key))
                values.(key)=a.(key);
            end
        end
        if ~isempty(fieldnames(values))
            all{j}=values;
        end
    end
    result{p}=all(~cellfun(@isempty,all));
end
end

function [stem,dim,expected]=styleDn(f,a,d)
stem='Fig_two_cycles_bolt_weld_damage'; dim=[17.8 14.0];
expected=capture(a);
assert(isequal(f.UserData.damage_D,d.D) && isequal(f.UserData.percent,d.P) && isequal(f.UserData.counts,d.C));
for i=1:13
    for c=1:2
        h=findall(f,'Tag',sprintf('damage_%d_%d',c,i));
        assert(isscalar(h) && isequal(h.XData,d.D(i,c)));
        clr=[0 .35 .64];
        if i>3, clr=[.38 .43 .46]; end
        if i>9, clr=[.02 .46 .36]; end
        h.MarkerEdgeColor=clr;
        h.MarkerFaceColor=clr;
        h.MarkerSize=3.5;
        if c==2, h.MarkerFaceColor='w'; h.MarkerSize=4.3; end
    end
end
for k=1:4
    h=findall(f,'Tag',sprintf('point_class_%d',k));
    assert(isscalar(h) && isequal(h.UserData,d.C(:,k)) && isequal(h.YData(:),d.P(:,k)));
end
set(a(1),'Position',[.126 .613 .346 .286]); set(a(2),'Position',[.605 .613 .354 .286]);
set(a(3),'Position',[.128 .166 .83 .31]);
for p=1:2
    a(p).XGrid='off';
    a(p).XAxis.Exponent=0;
    a(p).XTickLabel=string(a(p).XTick/1e-6);
    xlabel(a(p),'Damage per finite cycle (\times10^{-6})','Interpreter','tex');
end
for h=reshape(findall(f,'Type','legend'),1,[])
    h.Units='normalized';
    if contains(string(h.String{1}),'Cycle 1')
        h.Position=[.32 .926 .36 .035];
    else
        h.NumColumns=4;h.Orientation='horizontal';h.Position=[.20 .054 .70 .05];
    end
end
for h=reshape(findall(a(1),'Type','line'),1,[])
    if ~all(isnan(h.XData)), continue; end
    h.MarkerEdgeColor=[.27 .29 .30];
    if strcmp(h.Marker,'o'),h.MarkerFaceColor=[.27 .29 .30];end
end
removeNote(f,'Two prescribed');
a(3).XTick=0:25:100;
end

function [stem,dim,expected]=styleGain(f,a,d)
stem='Fig_registered_weld_damage_gain';dim=[17.8 10.3];
expected=capture(a);
for p=1:2
    lines=findall(a(p),'Type','line');
    t=d.weldPointData{p};
    h=lines(arrayfun(@(x) numel(x.XData)==height(t),lines));
    assert(isscalar(h) && isequal(h.XData(:),t.pooled_normalized_maximum) ...
        && isequal(h.YData(:),t.log10_gain));
    pos=[.11+(p-1)*.49 .195 .355 .685];
    a(p).Position=pos;
    a(p).XMinorTick='off';
    h.Color=[.29 .54 .48]; h.MarkerSize=2.7;
    for q=reshape(lines,1,[])
        if ~isscalar(q.XData), continue; end
        q.Color=[.02 .46 .36];
        if ismember(string(q.Marker),["s","square"]), q.MarkerFaceColor=[.02 .46 .36]; end
    end
    for legendObject=reshape(findall(f,'Type','legend'),1,[])
        if legendObject.Position(1)>=(p-1)*.49 && legendObject.Position(1)<p*.49
            legendObject.Position=[pos(1)-.04 .045 .435 .045];
        end
    end
    xlabel(a(p),'Larger point damage / pooled maximum');
end
end

function [stem,dim,expected]=styleCapacity(f,a)
stem='Fig_pure_Mz_inactive_main_bolt_capacity';dim=[17.8 13.5];
expected=capture(a);
for p=1:2
    a(p).Position=[.12+(p-1)*.485 .615 .357 .27];
    a(p).XGrid='off'; a(p).YGrid='off';
    a(p).XTick=[0 .1 .2 .3 .4 .5];
    a(p).YAxis.Exponent=0;
    a(p).YTickLabel=compose('%g',1000*a(p).YTick);
    xlabel(a(p),'Capacity coefficient of variation');
    ylabel(a(p),'Switch probability (\times10^{-3}%)','Interpreter','tex');
end
a(3).Position=[.29 .147 .45 .295];
removeNote(f,'Paired control with');
removeNote(f,'Same assumed');
for h=reshape(findall(f,'Type','legend'),1,[])
    h.Box='off'; h.FontSize=8; h.Location='northwest';
end
end

function removeNote(f,prefix)
for note=reshape(findall(f,'-property','String'),1,[])
    x=string(note.String);
    if ~isempty(x) && startsWith(x(1),prefix)
        delete(note);
    end
end
end

function [f,a,stem,dim,n]=makeSwitch(t)
stem='Fig_weld_control_across_closed_bending_paths';dim=[17.8 9.7];
[f,a]=newTwo;
x=log10(t.damage_ratio_54_2_ON_over_NO);
y=log10(t.damage_ratio_53_4_ON_over_NO);
assert(numel(x)==2808 && all(isfinite(x) & isfinite(y)));
switched=sign(x)~=sign(y);
assert(nnz(switched)==15 && nnz(x(switched)<0)==7 && nnz(y(switched)<0)==8);
method=startsWith(t.method,'DNV');
limit=ceil(max(abs([x;y])));
ax=a(1); zeroLines(ax,[-limit limit]);
md=plot(ax,x(method & ~switched),y(method & ~switched),'.','Color',[.02 .46 .36],...
    'LineStyle','none','MarkerSize',3,'DisplayName','DNV');
mi=plot(ax,x(~method & ~switched),y(~method & ~switched),'.','Color',[.52 .64 .58],...
    'LineStyle','none','MarkerSize',3,'DisplayName','IIW');
ms=plot(ax,x(switched),y(switched),'o','Color',[.37 .25 .57],'LineStyle','none',...
    'LineWidth',.85,'MarkerSize',4,'DisplayName','Order reversed');
xlim(ax,[-limit limit]);ylim(ax,[-limit limit]);
xlabel(ax,'log_{10} damage ratio, shallow path');ylabel(ax,'log_{10} damage ratio, deep path');
legend(ax,[md mi ms],'Location','northwest','Box','off');

ax=a(2);
subset=find(switched);
[~,order]=sort(x(subset));subset=subset(order);
for k=1:15
    plot(ax,[x(subset(k)) y(subset(k))],[k k],'-','Color',[.72 .74 .75],'LineWidth',.75);
end
xline(ax,0,':','Color',[.50 .52 .53],'LineWidth',.65);
s1=plot(ax,x(subset),1:15,'o','Color',[.02 .46 .36],'LineStyle','none',...
    'MarkerSize',3.9,'LineWidth',.95,'DisplayName','Shallow path');
s2=plot(ax,y(subset),1:15,'s','Color',[.37 .25 .57],'MarkerFaceColor',[.37 .25 .57],...
    'LineStyle','none','MarkerSize',3.7,'LineWidth',.9,'DisplayName','Deep path');
ylim(ax,[.3 15.7]);ax.YTick=[1 5 10 15];
legend(ax,[s1 s2],'Location','best','Box','off');
xlabel(ax,'log_{10} damage ratio');ylabel(ax,'Reversed station-method pairs');
n=numel(x);
end

function [f,a,stem,dim,n]=makeRanges(t)
stem='Fig_fixed_normal_weld_stress_range';dim=[17.8 10.0];
[f,a]=newTwo;
isDNV=startsWith(t.method,'DNV');
assert(nnz(isDNV)==1396 && nnz(~isDNV)==1412);
methods={'DNV','IIW'}; n=height(t);
limits=ceil(max([t.ON_range_MPa;t.NO02_range_MPa])*1.075*10)/10;
for p=1:2
    ax=a(p);
    if p==1, q=t(isDNV,:); else, q=t(~isDNV,:); end
    plot(ax,[0 limits],[0 limits],':','Color',[.50 .52 .53],'LineWidth',.7);
    curved=~strcmp(q.reference_projection,'planar');
    h1=plot(ax,q.NO02_range_MPa(~curved),q.ON_range_MPa(~curved),'.',...
        'Color',[.02 .46 .36],'MarkerSize',4,'LineStyle','none');
    h2=plot(ax,q.NO02_range_MPa(curved),q.ON_range_MPa(curved),'x',...
        'Color',[.59 .67 .62],'MarkerSize',2.7,'LineWidth',.6,'LineStyle','none');
    [~,index]=max(q.ON_minus_NO02_range_MPa);
    h3=plot(ax,q.NO02_range_MPa(index),q.ON_range_MPa(index),'s',...
        'Color',[.37 .25 .57],'MarkerSize',4.5,'LineWidth',.9,'LineStyle','none');
    legend(ax,[h1 h2 h3],{'Planar reference','Curved reference','Largest difference'},...
        'Location','southeast','Box','off');
    xlim(ax,[0 limits]);ylim(ax,[0 limits]);
    xlabel(ax,'Fixed-normal range, geometry fixed (MPa)');
    ylabel(ax,[methods{p} ' range, geometry updated (MPa)']);
end
end

function [f,a,stem,dim,n]=makeSector(t)
stem='Fig_weld_finite_damage_and_sector_control';dim=[17.8 9.7];
[f,a]=newTwo;
isDNV=startsWith(t.method,'DNV');
assert(nnz(isDNV)==1396 && nnz(~isDNV)==1412);
assert(all(t.ON_damage>0 & t.NO02_damage>0));
assert(all(ismember(t.ON_angle_deg,-60:2.5:60) & ismember(t.NO02_angle_deg,-60:2.5:60)));
n=height(t);
groups={isDNV,~isDNV};
labels={'DNV','IIW'};
colors={[.02 .46 .36],[.43 .59 .52]};
ax=a(1);
ref=10.^[floor(log10(min([t.ON_damage;t.NO02_damage]))) ceil(log10(max([t.ON_damage;t.NO02_damage])))];
plot(ax,ref,ref,':','Color',[.50 .52 .53],'LineWidth',.65,'HandleVisibility','off');
for k=1:2
    use=groups{k};
    plot(ax,t.NO02_damage(use),t.ON_damage(use),'.','Color',colors{k},'LineStyle','none',...
        'MarkerSize',4,'DisplayName',labels{k});
end
set(ax,'XScale','log','YScale','log','XLim',ref,'YLim',ref);
xlabel(ax,'Sector-envelope damage, geometry fixed');
ylabel(ax,'Sector-envelope damage, geometry updated');
legend(ax,'Location','northwest','Box','off');
ax=a(2);
plot(ax,[-60 60],[-60 60],':','Color',[.50 .52 .53],'LineWidth',.65,'HandleVisibility','off');
for k=1:2
    use=groups{k}; m={'o','+'};
    plot(ax,t.NO02_angle_deg(use),t.ON_angle_deg(use),m{k},...
        'Color',colors{k},'MarkerSize',2.8,'LineWidth',.6,...
        'LineStyle','none','DisplayName',labels{k});
end
xlim(ax,[-63 63]); ylim(ax,[-63 63]);xticks(ax,-60:30:60);yticks(ax,-60:30:60);
xlabel(ax,'Controlling angle, geometry fixed (deg)');
ylabel(ax,'Controlling angle, geometry updated (deg)');
legend(ax,'Location','southeast','Box','off');
end

function [f,a,stem,dim,n]=makeZeros(u,z)
stem='Fig_spatial_preload_zero_and_positive_damage';dim=[17.8 9.4];
[f,a]=newTwo;
z0=cell(1,4); p=1;
for d={u,z}
    d=d{1};
    for group=["main","side"]
        z0{p}=d(strcmp({d.population},group) & strcmp({d.resistance},'EC3')); p=p+1;
    end
end
counts=zeros(4,4); magnitude=zeros(4,1);
for p=1:4
    v=z0{p}.zero_categories;
    fn=fieldnames(v);
    assert(numel(fn)==4);
    counts(p,:)=cellfun(@(k) v.(k),fn).';
    assert(sum(counts(p,:))==z0{p}.point_count);
    magnitude(p)=z0{p}.max_abs_range_change_MPa;
end
assert(sum(counts(1:2,2:3),'all')==5853 && sum(counts(3:4,2:3),'all')==10613);
n=sum(counts(:,2:3),'all');
ax=a(1);
hh=bar(ax,1:4,counts(:,2:3),'grouped','BarWidth',.78);
hh(1).FaceColor=[0 .35 .64];hh(2).FaceColor=[.57 .33 .62];set(hh,'EdgeColor','none');
labels={'Main, U','Side, U','Main, 45°','Side, 45°'};
xticks(ax,1:4);xticklabels(ax,labels);ylabel(ax,'Number of paired material points');
legend(ax,hh,{'Zero to positive','Positive to zero'},'Location','northwest','Box','off');
ax=a(2);
for k=1:4
    clr=[0 .35 .64]; if mod(k,2)==0, clr=[.38 .43 .46]; end
    bar(ax,k,magnitude(k),'FaceColor',clr,'EdgeColor','none','BarWidth',.52);
end
xticks(ax,1:4);xticklabels(ax,labels);ylabel(ax,'Maximum absolute range change (MPa)');
end

function [f,a]=newTwo
f=figure('Visible','off','Color','white','Units','centimeters',...
    'Position',[2 2 17.8 9.6],'Renderer','painters','Resize','off');
a=gobjects(1,2);
for k=1:2
    a(k)=axes(f,'Position',[.115+(k-1)*.49 .18 .345 .70]);hold(a(k),'on');
end
end

function zeroLines(ax,range)
plot(ax,range,[0 0],':','Color',[.48 .49 .49],'LineWidth',.65);
plot(ax,[0 0],range,':','Color',[.48 .49 .49],'LineWidth',.65);
end

function finish(f,a,dim)
font='Times New Roman';
set(f,'Units','centimeters','Position',[2 2 dim],'Renderer','painters','Resize','off');
set(f,'PaperUnits','centimeters','PaperSize',dim,'PaperPosition',[0 0 dim],...
    'InvertHardcopy','off','Color','white');
set(findall(f,'-property','FontName'),'FontName',font);
set(findall(f,'-property','FontSize'),'FontSize',8);
for h=reshape(findall(f,'-property','LineWidth'),1,[])
    h.LineWidth=max(.6,min(1.1,h.LineWidth));
end
for h=reshape(findall(f,'Type','legend'),1,[])
    h.ItemTokenSize=[13 8];
end
for p=1:numel(a)
    a(p).Title.String='';
    set(a(p),'FontName',font,'FontSize',8,'LineWidth',.65,'Box','off','TickDir','out',...
        'LabelFontSizeMultiplier',1,'Tag',sprintf('paper_axes_%d',p));
end
drawnow;
for p=1:numel(a)
    r=a(p).Position; id=sprintf('(%c)',char('a'+p-1));
    annotation(f,'textbox',[r(1) r(2)+r(4)+.006 .045 .036],'String',id,...
        'EdgeColor','none','FontName',font,'FontWeight','bold','FontSize',10,'Margin',0,'Tag',id);
end
annotation(f,'rectangle',[.001 .001 .998 .998],'EdgeColor','white','LineWidth',.6);
end

function closeFigure(f)
if isgraphics(f),close(f);end
end
