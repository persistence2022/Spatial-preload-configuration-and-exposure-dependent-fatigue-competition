function draw_energy_and_window_figures()
here=fileparts(mfilename('fullpath'));
d=jsondecode(fileread(fullfile(here,'source_data','figure_plot_words.json')));
e=plotEnergy(here,d.energy);
w=plotWindows(here,d);
saveJson(fullfile(here,'figure_native_word_readback.json'),struct('energy',e,'windows',w,...
    'new_FE',false,'rainflow_recomputed',false,'large_scientific_payload_read',false));
end

function report=plotEnergy(here,e)
f=canvas(18,12.75);
positions=[.125 .575 .355 .275;.600 .575 .355 .275;.125 .160 .355 .275;.600 .160 .355 .275];
x=[1:8 10];
cases={'baseline','refined'};
colors=[.34 .40 .45;.00 .34 .61];
markers={'o','s'};
metrics={{'etotal'},{'rnet'},{'wpath'},{'elastic_start','elastic_end'}};
labels={'Signed ETOTAL change (N mm)','Normalized energy change, R_net',...
    'Work variation (kN m)','Elastic strain energy, ALLSE (kN m)'};
lineLabels={'Baseline','Refined, half cap'};
handles=gobjects(1,2);
values=struct();
limits={[-2.95 2.95],[-.0004 .0094],[-1e5 3.26e6],[-1e5 3.80e6]};
count=0; missing=0;
for i=1:4
    a=plotAxes(f,positions(i,:));
    if i<=2
        b=limits{i};
        patch(a,[.55 4.5 4.5 .55],[b(1) b(1) b(2) b(2)],[.955 .962 .967],...
            'EdgeColor','none','HandleVisibility','off');
    end
    for j=1:2
        for h=1:numel(metrics{i})
            key=metrics{i}{h};
            v=fromWords(e.(cases{j}).(key));
            id=sprintf('energy_%d_%d_%d',i,j,h);
            values.(id)=v;
            if h==1 && i==4
                style='--';
            else
                style='-';
            end
            dot=markers{j};
            if i==4 && h==1
                dot='+';
            end
            line(a,[x(1:8) NaN x(end)],[v(1:8)' NaN v(9)],'Color',colors(j,:),...
                'LineStyle',style,'LineWidth',.75,'Marker',dot,'MarkerSize',3+.7*(j==1),...
                'MarkerFaceColor','none','Tag',id);
            count=count+sum(isfinite(v));
            missing=missing+sum(isnan(v));
        end
        if i==1
            handles(j)=tagged(f,sprintf('energy_%d_%d_1',i,j));
        end
    end
    xline(a,9,':','Color',[.61 .66 .68],'HandleVisibility','off');
    xlim(a,[.55 10.5]); ylim(a,limits{i});
    a.XTick=x; a.XTickLabel={'1','2','3','4','5','6','7','8','All 5-8'};
    if i==2
        a.YTick=0:.002:.008; a.YTickLabel={'0','0.002','0.004','0.006','0.008'};
    elseif i>=3
        a.YTick=(0:3)*1e6; a.YTickLabel={'0','1','2','3'};
    end
    a.YAxis.Exponent=0;
    a.Layer='top';
    ylabel(a,labels{i},'Interpreter','none');
    if i>=3
        xlabel(a,'Original step or service aggregate','Interpreter','none');
    end
    a.XTickLabelRotation=0;
    panel(a,i,1.18);
end
l=legend(handles,lineLabels,'FontName','Times New Roman','FontSize',8,...
    'Orientation','horizontal','Box','off','AutoUpdate','off');
l.Units='normalized'; l.Position=[.31 .927 .38 .045];
axesHandles=findall(f,'Type','axes');
for i=1:4
    a=tagged(f,sprintf('paper_panel_%d',i));
    a.Parent.Position=positions(i,:);
end
assert(numel(axesHandles)==4);
stem=fullfile(here,'Fig_same51_full_service_energy');
saveAll(f,stem);
q=openfig([stem '.fig'],'invisible');
fields=fieldnames(values);
for i=1:numel(fields)
    h=tagged(q,fields{i});
    v=values.(fields{i});
    assert(sameWords(h.XData,[x(1:8) NaN x(end)]));
    assert(sameWords(h.YData,[v(1:8)' NaN v(9)]));
end
assertFormat(q,4); close(q);
assert(count==74 && missing==16);
report=struct('source_rows',18,'data_curves',numel(fields),'finite_values_verified',count,...
  'source_missing_values_retained',missing,'separate_aggregate_marker',true,...
  'normalized_denominator_and_independent_path_variation_distinct',true);
end

function report=plotWindows(here,d)
f=canvas(18,8.1);
a=plotAxes(f,[.114 .24 .359 .58]);
b=plotAxes(f,[.608 .24 .358 .58]);
x=d.old_new_frames;
counts=d.record_totals;
pct=fromWords(d.retained_percent_words);
assert(isequal(x(:),(2741:66:3269)') && numel(counts)==9 && numel(pct)==8);
assert(counts(1)==5756 && counts(9)==5816);
plot(a,x,counts,'-o','Color',[.23 .32 .38],'LineWidth',1.05,'MarkerSize',3.5,...
    'MarkerFaceColor','white','Tag','window_totals');
plot(b,x(2:end),pct,'-o','Color',[.02 .46 .35],'LineWidth',1.05,'MarkerSize',3.5,...
    'MarkerFaceColor','white','Tag','window_exact_retained');
for ax=[a b]
    xlim(ax,[2724 3286]); xticks(ax,x(1:2:9)); ax.YAxis.Exponent=0;
    xlabel(ax,'Frames in window','Interpreter','none');
end
ylim(a,[5740 5830]); a.YTick=5740:20:5820;
ylim(b,[0 5]); b.YTick=0:5;
ylabel(a,'Total cycle records','Interpreter','none');
ylabel(b,'Exact retention from prior window (%)','Interpreter','none');
panel(a,1);panel(b,2);
stem=fullfile(here,'Fig_Own68_rainflow_window_identity');
saveAll(f,stem);
q=openfig([stem '.fig'],'invisible');
h=tagged(q,'window_totals');
assert(sameWords(h.XData,x) && sameWords(h.YData,counts));
h=tagged(q,'window_exact_retained');
assert(sameWords(h.XData,x(2:end)) && sameWords(h.YData,pct));
assertFormat(q,2); close(q);
report=struct('windows',9,'adjacent_extensions',8,'total_counts_verified',9,...
    'exact_prior_retention_ratios_verified',8,'full_cycle_records_recounted',false);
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

function panel(ax,num,height)
if nargin<3
    height=1.06;
end
outside = max(-.15,(.035-ax.Position(1))/ax.Position(3));
text(ax,outside,height,sprintf('(%s)',char(96+num)),'Units','normalized',...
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

function assertFormat(fig,panelCount)
assert(isempty(findall(fig,'Type','image')));
for n=1:panelCount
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
