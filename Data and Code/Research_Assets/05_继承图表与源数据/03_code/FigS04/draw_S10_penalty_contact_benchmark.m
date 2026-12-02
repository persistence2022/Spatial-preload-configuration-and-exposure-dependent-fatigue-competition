function draw_S10_penalty_contact_benchmark
                                                                           
assert(strcmp(version('-release'),'2024b'));
out=fileparts(mfilename('fullpath'));
stage=fileparts(fileparts(out));
home=fullfile(stage,'04_结果','contact_benchmark');
t=readtable(fullfile(home,'contact_penalty_identification.csv'),'TextType','string','VariableNamingRule','preserve');
j=jsondecode(fileread(fullfile(home,'contact_penalty_identification.json')));
assert(strcmp(j.status,'actual_native_benchmark') && j.completed_cases==48 && j.all_required_completed);
assert(height(t)==48 && all(t.delta_ALLFD_Nmm==0) && numel(unique(t.job))==48);
assert(all(t.minimum_pressure_MPa>0) && all(t.maximum_friction_utilization<1));
assert(max(t.maximum_abs_opening_mm)<4.2e-19);
kinds=["constant","variable","reverse","hold"];
ff=[.005 .001 .0002];
grids=[20 40 80 160];
for k=1:4
    for ff0=ff
        for n=grids
            assert(nnz(t.kind==kinds(k) & t.slip_tolerance==ff0 & t.increments==n)==1);
        end
    end
end
font='Times New Roman';
assert(any(strcmpi(listfonts,font)));
ink=[.16 .18 .20]; gray=[.38 .43 .46]; orange=[.82 .34 .08]; reverse=[.53 .23 .05];
colors=[gray;orange;reverse;ink];
markers={'s','o','^','d'};
styles={':','-','--','-.'};
f=figure('Visible','off','Color','w','Units','centimeters','Position',[2 2 18 14.5],...
    'DefaultTextFontName',font,'DefaultTextFontSize',8,'InvertHardcopy','off');
c=onCleanup(@() close(f)); %#ok<NASGU>
set(f,'PaperUnits','centimeters','PaperSize',[18 14.5],'PaperPositionMode','manual','PaperPosition',[0 0 18 14.5]);
a=axesAt(f,[.125 .598 .342 .264],'a');
b=axesAt(f,[.618 .598 .342 .264],'b');
c1=axesAt(f,[.125 .130 .342 .295],'c');
d=axesAt(f,[.618 .130 .342 .295],'d');
ylines=[.73 .75 .78];
yline(a,0,'-','Color',ylines,'LineWidth',.5);
plot(c1,[-.753 .753],[-.753 .753],':','Color',ylines,'LineWidth',.8);
h=gobjects(4,1); nonpositive=0;
for k=1:4
    st=t(t.kind==kinds(k),:);
    fine=st(st.increments==160,:);
    [~,order]=ismember(ff,fine.slip_tolerance);
    assert(all(order>0));
    fine=fine(order,:);
    h(k)=trace(a,1:3,fine.delta_ALLCCDW_Nmm,markers{k},styles{k},colors(k,:),k);
    z=st(st.slip_tolerance==ff(1),:);
    [~,order]=ismember(grids,z.increments);
    assert(all(order>0));
    z=z(order,:);
    val=abs(z.delta_ETOTAL_Nmm);
    nonpositive=nonpositive+nnz(val==0);
    where=val>0;
    trace(b,grids(where),val(where),markers{k},styles{k},colors(k,:),k);
    trace(c1,fine.candidate_variable_stiffness_term_Nmm,fine.delta_ALLCCDW_Nmm,...
        markers{k},'none',colors(k,:),k);
    trace(d,st.minimum_pressure_MPa,st.maximum_friction_utilization,markers{k},'none',colors(k,:),k);
end
assert(nonpositive==0,'This source contains an exact zero in panel b.');
for ax=[a b c1 d]
    set(ax,'YGrid','on','YMinorGrid','off','YMinorTick','off');
end
set(a,'XTick',1:3,'XLim',[.72 3.28],'XTickLabel',{'0.005','0.001','0.0002'},...
    'YLim',[-.77 .77],'YTick',[-.6 -.3 0 .3 .6]);
xlabel(a,'Allowable elastic slip fraction, F_{f}');
ylabel(a,['Cycle-end ' char(916) 'ALLCCDW (N mm)'],'Interpreter','none');
set(b,'XScale','log','XLim',[17 186],'XTick',grids,'XTickLabel',{'20','40','80','160'},...
    'YScale','log','YLim',[1e-15 3e-4],'YTick',[1e-15 1e-12 1e-9 1e-6 1e-4]);
xlabel(b,'Increments per cycle');
ylabel(b,['Cycle-end |' char(916) 'ETOTAL| (N mm)'],'Interpreter','none');
set(c1,'XLim',[-.78 .78],'YLim',[-.78 .78],'XTick',[-.6 -.3 0 .3 .6],'YTick',[-.6 -.3 0 .3 .6]);
axis(c1,'square');
letterC=findobj(c1,'Type','text','String','(c)');
letterC.Position(1)=-.59;
xlabel(c1,'Independent variable-stiffness work (N mm)');
ylabel(c1,['Native ' char(916) 'ALLCCDW (N mm)'],'Interpreter','none');
set(d,'XLim',[41 103],'YLim',[0 .48],'XTick',[45 60 75 90 100],'YTick',[0 .15 .30 .45]);
xlabel(d,'Minimum contact pressure (MPa)');
ylabel(d,'Maximum friction utilization');

lg=legend(a,h,{'Constant pressure','Variable pressure','Reversed phase','Fixed displacement'},...
    'Orientation','horizontal','Box','off','AutoUpdate','off');
lg.FontName=font;
lg.FontSize=8;
lg.Units='normalized';
lg.Position=[.125 .927 .84 .022];
drawnow;

base=string(fullfile(out,'FigS10_closed_stick_penalty_contact_benchmark'));
for suffix=[".fig",".svg",".pdf",".png","_data.mat"]
    assert(~isfile(base+suffix),'Output already exists.');
end
savefig(f,base+".fig");
save(base+"_data.mat",'t','kinds','ff','grids','-v7');
print(f,char(base+".svg"),'-dsvg','-painters');
edge=annotation(f,'rectangle',[.001 .001 .998 .998],'EdgeColor',[1 1 1],'FaceColor','none','LineWidth',.1);
exportgraphics(f,char(base+".pdf"),'ContentType','vector','BackgroundColor','white');
delete(edge);
print(f,char(base+".png"),'-dpng','-r300');
check=openfig(base+".fig",'invisible');
closeCheck=onCleanup(@()close(check)); %#ok<NASGU>
ax=findobj(check,'Type','axes');
assert(numel(ax)==4 && all(strcmp({ax.FontName},font)) && all([ax.FontSize]==8));
assert(all(arrayfun(@(a0) a0.YLabel.FontSize==8 && a0.XLabel.FontSize==8 && isempty(a0.Title.String),ax)));
letters=findobj(check,'Type','text','FontSize',10,'FontWeight','bold');
assert(isequal(sort(string({letters.String})),["(a)","(b)","(c)","(d)"]));
line=findobj(check,'Type','line');
y=line(1).YData;
line(1).YData=y+1;
assert(isequal(line(1).YData,y+1));
line(1).YData=y;
fprintf('R%s, actual editable vector figure; 48 archived cases, 12 fine-grid pairs, 16 positive drift magnitudes.\n',version('-release'));
end

function ax=axesAt(f,pos,l)
ax=axes(f,'Position',pos,'FontName','Times New Roman','FontSize',8,...
    'LabelFontSizeMultiplier',1,'TitleFontSizeMultiplier',1,'Box','off',...
    'LineWidth',.6,'TickDir','out','XColor',[.16 .18 .20],'YColor',[.16 .18 .20],...
    'GridColor',[.77 .80 .83],'GridAlpha',.46,'Layer','top');
hold(ax,'on');
text(ax,-.26,1.12,['(' l ')'],'Units','normalized','FontSize',10,...
    'FontWeight','bold','Color','k','Clipping','off');
end

function h=trace(ax,x,y,mark,style,color,k)
face='w';
if k==2
    face=color;
end
h=plot(ax,x,y,'Marker',mark,'MarkerSize',4.1,'Color',color,...
    'MarkerEdgeColor',color,'MarkerFaceColor',face,'LineStyle',style,'LineWidth',.95);
end
