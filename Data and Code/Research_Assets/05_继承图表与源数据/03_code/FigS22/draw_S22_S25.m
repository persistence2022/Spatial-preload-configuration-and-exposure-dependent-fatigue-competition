function draw_S22_S25()
root = fileparts(mfilename('fullpath'));
fns = {@beamAxial,@beamBiaxial,@sectionDirections,@solidIncrements};
folders = {'beam_pure_axial_strain_and_area','biaxial_beam_section_integration',...
    'finite_rotation_beam_material_directions','solid_stress_first_service_increment'};
stems = {'FigS22_beam_pure_axial_strain_and_area','FigS23_biaxial_beam_section_integration',...
    'FigS24_finite_rotation_beam_material_directions','FigS25_solid_stress_first_service_increment'};
counts = [2 6 3 6];
for i=1:numel(fns)
    folder = fullfile(root,folders{i});
    d = jsondecode(fileread(fullfile(folder,'plot_data.json')));
    f = fns{i}(d);
    c = onCleanup(@() close(f));
    PaperFigure.export(f,folder,stems{i},counts(i),d);
    clear c
end
end

function f = beamAxial(d)
p = PaperFigure.colors();
f = PaperFigure.create(12.4);
places=[.145 .185 .35 .60;.640 .185 .315 .60];
labels={'Axial strain contrast (µε)','Conditional area change (%)'};
color=[p.blue;p.gray;p.blue;p.gray];
style={'--','--','-','-'};
marker={'o','d','o','d'};
face={'w',p.gray,'w',p.gray};
for k=1:2
    ax=PaperFigure.axes(f,places(k,:),char('a'+k-1),-.26,1.09);
    yline(ax,0,'Color',p.guide,'LineWidth',.6);
    for j=1:4
        d0=d.branches(j);
        x=d0.x;
        if k==1
            y=d0.strain;
        else
            y=(d0.alo+d0.ahi)/2;
            PaperFigure.interval(ax,x,y,d0.alo,d0.ahi,color(j,:),'none');
        end
        ph(j)=plot(ax,x,y,'LineStyle',style{j},'Color',color(j,:),...
            'LineWidth',.9,'Marker',marker{j},'MarkerFaceColor',face{j},...
            'MarkerSize',4.8-(~mod(j,2))*.95); %#ok<AGROW>
    end
    set(ax,'XScale','log','XLim',[.18 11],'XTick',[.25 1 8],...
        'XTickLabel',{'0.25','1','8'},'XMinorTick','off','YGrid','on');
    xlabel(ax,'End displacement (mm)');
    ylabel(ax,labels{k});
    if k==1
        ylim(ax,[-510 30]); yticks(ax,[-500 -375 -250 -125 0]);
        lg=PaperFigure.legend(ax,ph,{'Linear geometry, 21.653 mm','Linear geometry, 12.095 mm',...
           'Nonlinear geometry, 21.653 mm','Nonlinear geometry, 12.095 mm'},'north',2);
        lg.Units='normalized'; lg.Position(1)=.26; lg.Position(2)=.91;
    else
        ylim(ax,[-1.82 .10]); yticks(ax,[-1.75 -1.25 -.75 -.25 0]);
    end
end
end

function f = beamBiaxial(d)
p=PaperFigure.colors();
f=PaperFigure.create(15.0);
assert(isequal(size(d.bounds),[2 3 8]));
places=[.143 .61 .221 .247; .455 .61 .221 .247; .768 .61 .187 .247; ...
        .143 .19 .221 .247; .455 .19 .221 .247; .768 .19 .187 .247];
labels={'SF1 bound (N)','SM1 bound (N·mm)','SM2 bound (N·mm)'};
for k=1:6
    ax=PaperFigure.axes(f,places(k,:),char('a'+k-1),-.36,1.20);
    r=1+floor((k-1)/3);
    channels= (r-1)*4+(1:4);
    field=1+mod(k-1,3);
    first=reshape(d.bounds(1,field,channels),1,[]);
    second=reshape(d.bounds(2,field,channels),1,[]);
    assert(all(first>0) && all(second>0) && all(first<second));
    a=plot(ax,1:4,first,'-o','Color',p.blue,'MarkerFaceColor','w',...
        'MarkerSize',4.0,'LineWidth',.85);
    b=plot(ax,1:4,second,'--s','Color',p.gray,'MarkerFaceColor','w',...
        'MarkerSize',3.8,'LineWidth',.85);
    set(ax,'YScale','log','YMinorTick','off','YLim',[1e-11 3e4],...
        'YTick',[1e-10 1e-6 1e-2 1e2],'YTickLabel',{'10^{-10}','10^{-6}','10^{-2}','10^2'},...
        'XLim',[.70 4.30],'XTick',1:4,'YGrid','on','YMinorGrid','off');
    ylabel(ax,labels{field});
    if r==2, xlabel(ax,'Biaxial increment'); end
    if field==1
        radii={'r = 12.095 mm','r = 21.653 mm'};
        text(ax,.97,.76,radii{r},'Units','normalized','HorizontalAlignment','right','VerticalAlignment','top');
    end
    if k==1
        lg=PaperFigure.legend(ax,[a b],{'Deformed chord, 256.25 mm','Initial chord, 256 mm'},'north',2);
        lg.Units='normalized'; lg.Position(1)=.39; lg.Position(2)=.939;
    end
end
end

function f = sectionDirections(d)
p=PaperFigure.colors();
f=PaperFigure.create(15.0);
places=[.155 .753 .795 .156;.155 .463 .795 .162;.155 .153 .795 .173];
xi=d.FIL_LPF;
assert(numel(xi)==101 && all(diff(xi)>0));
ax=PaperFigure.axes(f,places(1,:),'a',-.155,1.36);
h(1)=plot(ax,xi,d.n1_deg,'-','Color',p.blue,'LineWidth',1.05);
h(2)=plot(ax,xi,d.n2_deg,'--','Color',p.gray,'LineWidth',1.0);
h(3)=plot(ax,xi,d.n3_deg,'-.','Color',p.green,'LineWidth',1.0);
set(ax,'YLim',[0 1.05],'YTick',[0 .25 .5 .75 1]);
ylabel(ax,'Maximum angle (°)'); lpfAxis(ax);
lg=PaperFigure.legend(ax,h,{'Direction 1','Direction 2','Cross product'},'north',3);
lg.Units='normalized'; lg.Position(2)=.930;

ax=PaperFigure.axes(f,places(2,:),'b',-.155,1.34);
a=plot(ax,xi,d.mean_nominal_main,'-','Color',p.blue,'LineWidth',1.0);
b=plot(ax,xi,d.mean_nominal_side,'--','Color',p.gray,'LineWidth',1.0);
set(ax,'YLim',[0 1.19],'YTick',[0 .25 .50 .75 1]);
ylabel(ax,'Maximum |stress contrast| (MPa)'); lpfAxis(ax);
lg=PaperFigure.legend(ax,[a b],{'Main bolts','Side bolts'},'north',2);
lg.Units='normalized'; lg.Position(2)=.644;

ax=PaperFigure.axes(f,places(3,:),'c',-.155,1.34);
a=plot(ax,xi,d.min_SF1_kN,'-','Color',p.ink,'LineWidth',1.0);
b=plot(ax,xi,d.max_SF1_kN,'--','Color',p.ink,'LineWidth',1.0);
set(ax,'YLim',[274 294],'YTick',[275 280 285 290]);
ylabel(ax,'Axial section force (kN)'); lpfAxis(ax); xlabel(ax,'Load proportionality factor');
lg=PaperFigure.legend(ax,[a b],{'Minimum','Maximum'},'north',2);
lg.Units='normalized'; lg.Position(2)=.343;
end

function lpfAxis(ax)
set(ax,'XLim',[0 .44],'XTick',[0 .1 .2 .3 .4],'YGrid','on');
end

function f = solidIncrements(d)
p=PaperFigure.colors();
f=PaperFigure.create(14.8);
places=[.137 .62 .221 .246; .448 .62 .221 .246; .758 .62 .196 .246; ...
        .137 .17 .221 .246; .448 .17 .221 .246; .758 .17 .196 .246];
labels={'S11','S22','S33','S12','S13','S23'};
assert(isequal(size(d.extrema),[6 6 2]));
for j=1:6
    ax=PaperFigure.axes(f,places(j,:),char('a'+j-1),-.31,1.18);
    yline(ax,0,'Color',p.guide,'LineWidth',.65);
    L=reshape(d.extrema(j,:,1),1,[])*1000;
    U=reshape(d.extrema(j,:,2),1,[])*1000;
    assert(all(L<=U));
    for n=1:6
        plot(ax,n*[1 1],[L(n),U(n)],'Color',p.guide,'LineWidth',.85);
    end
    lo=PaperFigure.dot(ax,1:6,L,p.blue,'o','w');
    hi=PaperFigure.dot(ax,1:6,U,p.green,'s',p.green);
    set(ax,'XLim',[.50 6.50],'XTick',1:6,'YLim',[-1.25 1.25],...
        'YTick',[-1 -.5 0 .5 1],'YGrid','on');
    ylabel(ax,[char(916) labels{j} ' (kPa)'],'Interpreter','none');
    if j>3, xlabel(ax,'Solid instance'); end
    if j==1
        lg=PaperFigure.legend(ax,[lo hi],{'Minimum','Maximum'},'north',2);
        lg.Units='normalized'; lg.Position(1)=.44; lg.Position(2)=.940;
    end
end
end

