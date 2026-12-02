function draw_S18_S21()
root = fileparts(mfilename('fullpath'));
fns = {@connectorCoupon,@endMomentBalance,@pretensionOffset,@contactOriginTest};
folders = {'connector_coupon_calibration','flange_bolt_end_moment_residual',...
    'pretension_projection_and_normal_offset','contact_moment_origin_invariance'};
stems = {'FigS18_connector_coupon_calibration','FigS19_flange_bolt_end_moment_residual',...
    'FigS20_pretension_projection_and_normal_offset','FigS21_contact_moment_origin_invariance'};
counts = [3 2 3 2];
for i=1:numel(fns)
    folder = fullfile(root,folders{i});
    d = jsondecode(fileread(fullfile(folder,'plot_data.json')));
    f = fns{i}(d);
    c = onCleanup(@() close(f));
    PaperFigure.export(f,folder,stems{i},counts(i),d);
    clear c
end
end

function f = connectorCoupon(d)
p = PaperFigure.colors();
f = PaperFigure.create(12.8);
c = [p.blue;p.gray;p.green];
mark = {'o','s','^'};
ax = PaperFigure.axes(f,[.13 .62 .822 .26],'a',-.124,1.21);
yline(ax,0,'Color',p.guide,'LineWidth',.6);
h = gobjects(1,3);
for j=1:3
    pos = (1:3)+(j-2)*.148;
    for i=1:3
        plot(ax,pos(i)*[1 1],[0 d.moment(i,j)],'Color',c(j,:),'LineWidth',.65);
    end
    h(j)=PaperFigure.dot(ax,pos,d.moment(:,j),c(j,:),mark{j},'w');
end
set(ax,'XLim',[.50 3.50],'XTick',1:3,'XTickLabel',...
    {'Pure in-plane couple','Couple + net force','Parallel-couple holdout'},...
    'YLim',[-165 180],'YTick',[-150 -75 0 75 150],'YGrid','on');
ylabel(ax,'Support moment (N·mm)');
lg = PaperFigure.legend(ax,h,{'M_x','M_y','M_z'},'north',3);
lg.Units='normalized'; lg.Position(2)=.896;

ax = PaperFigure.axes(f,[.13 .125 .345 .29],'b',-.284,1.20);
yline(ax,0,'Color',p.guide,'LineWidth',.6);
for j=1:3
    plot(ax,j*[1 1],[0 d.force(j)],'Color',c(j,:),'LineWidth',.65);
    PaperFigure.dot(ax,j,d.force(j),c(j,:),mark{j},'w');
end
set(ax,'XLim',[.5 3.5],'XTick',1:3,'XTickLabel',{'F_x','F_y','F_z'},...
    'YLim',[-.37 .27],'YTick',[-.3 -.2 -.1 0 .1 .2],'YGrid','on');
ylabel(ax,'Net support force (N)');

ax = PaperFigure.axes(f,[.645 .125 .307 .29],'c',-.31,1.20);
yline(ax,0,'Color',p.guide,'LineWidth',.6);
for j=1:2
    z=d.point(j)*1e6;
    plot(ax,j*[1 1],[0 z],'Color',p.orange,'LineWidth',.65);
    PaperFigure.dot(ax,j,z,p.orange,mark{j},'w');
end
set(ax,'XLim',[.5 2.5],'XTick',1:2,'XTickLabel',{'Nodal position','Connector motion'},'XTickLabelRotation',0,...
    'YLim',[-31 6],'YTick',[-30 -20 -10 0],'YGrid','on');
ylabel(ax,'Gap deviation (pm)');
end

function f = endMomentBalance(d)
p = PaperFigure.colors();
f = PaperFigure.create(11.1);
labels = {'A / X','A / Y','A / Z','B / X','B / Y','B / Z',...
    'C / X','C / Y','C / Z','D / X','D / Y','D / Z'};
sets = {find(~d.includes_zero),find(d.includes_zero)};
units = {'End-moment residual (N·mm)','End-moment residual (10^{-6} N·mm)'};
colors = [p.blue;p.gray;p.green];
places = [.15 .16 .354 .69;.655 .16 .30 .69];
factors = [1 1e6];
for panel=1:2
    ax=PaperFigure.axes(f,places(panel,:),char('a'+panel-1),-.25,1.115);
    xline(ax,0,'Color',p.guide,'LineWidth',.7);
    idx=sets{panel};
    for row=1:length(idx)
        j=idx(row); cc=colors(mod(j-1,3)+1,:);
        q=factors(panel);
        PaperFigure.hinterval(ax,d.point(j)*q,row,d.lo(j)*q,d.hi(j)*q,cc,'o');
    end
    set(ax,'YDir','reverse','YLim',[.48 length(idx)+.52],'YTick',1:length(idx),...
        'YTickLabel',labels(idx),'XGrid','on');
    xlabel(ax,units{panel});
    if panel==1
        xlim(ax,[-174 28]);
        xticks(ax,[-160 -120 -80 -40 0]);
        ylabel(ax,'Bolt cut / component');
    else
        newLo = min(d.lo(idx))*q; newHi=max(d.hi(idx))*q;
        edge=.08*(newHi-newLo);
        xlim(ax,[newLo-edge newHi+edge]);
    end
end
end

function f = pretensionOffset(d)
p = PaperFigure.colors();
f = PaperFigure.create(15.0);
xs=1:4; labels={'A','B','C','D'};
ax=PaperFigure.axes(f,[.17 .758 .782 .155],'a',-.154,1.36);
PaperFigure.dot(ax,xs,d.rf/1000,p.blue,'o','w');
set(ax,'YGrid','on','YLim',[289.84 290.82],'YTick',[289.9 290.2 290.5 290.8]);
ylabel(ax,'Axial reaction (kN)');
cutAxis(ax,xs,labels);

ax=PaperFigure.axes(f,[.17 .46 .782 .165],'b',-.154,1.36);
assert(all(d.cell_half==d.cell_half(1), 'all'));
r=d.cell_half(1);
patch(ax,[.5 4.5 4.5 .5],[-r -r r r],[.91 .93 .95],'EdgeColor','none');
yline(ax,0,'Color',p.guide,'LineWidth',.65);
PaperFigure.interval(ax,xs,d.diff,d.diff_lo,d.diff_hi,p.blue,'o');
set(ax,'YLim',[-20 20],'YTick',[-15 0 15],'YGrid','on');
ylabel(ax,'Axial force contrast (mN)');
cutAxis(ax,xs,labels);

ax=PaperFigure.axes(f,[.17 .145 .782 .175],'c',-.154,1.38);
u=d.u*1000; lo=d.alo*1000; hi=d.ahi*1000;
center=(lo+hi)/2;
hh = PaperFigure.interval(ax,xs,center,lo,hi,p.gray,'none');
hu = PaperFigure.dot(ax,xs,u,p.blue,'o','w');
legendObj=PaperFigure.legend(ax,[hu hh],{'Saved control displacement','Conditional offset interval'},'north',2);
legendObj.Units='normalized'; legendObj.Position(2)=.338;
set(ax,'YLim',[228.223 228.282],'YTick',[228.225 228.245 228.265 228.280],...
    'YTickLabel',{'228.225','228.245','228.265','228.280'},'YGrid','on');
ylabel(ax,'Normal offset (µm)');
cutAxis(ax,xs,labels); xlabel(ax,'Bolt cut');
end

function cutAxis(ax,xs,labels)
set(ax,'XLim',[.5 4.5],'XTick',xs,'XTickLabel',labels);
end

function f = contactOriginTest(d)
p = PaperFigure.colors();
f = PaperFigure.create(10.0);
ax = PaperFigure.axes(f,[.162 .58 .786 .28],'a',-.15,1.24);
set(ax,'YLim',[.5 2.5],'YTick',[1 2],'YTickLabel',{'Total','Pressure'},...
    'XLim',[-1 8],'XTick',[-1 0 2 4 6 8],'XGrid','on');
xline(ax,0,'Color',p.guide,'LineWidth',.75);
span(ax,2,d.bounds(1,:),p.orange);
span(ax,1,d.bounds(2,:),p.orange);
xlabel(ax,'Force-parallel moment difference (N·mm)');

ax = PaperFigure.axes(f,[.162 .16 .786 .20],'b',-.15,1.32);
set(ax,'YLim',[.65 1.35],'YTick',1,'YTickLabel',{'Friction'},...
    'XLim',[-16 4],'XTick',[-16 -12 -8 -4 0 4],'XGrid','on');
xline(ax,0,'Color',p.guide,'LineWidth',.75);
span(ax,1,d.bounds(3,:)*1000,p.orange);
xlabel(ax,'Force-parallel moment difference (mN·mm)');
end

function span(ax,row,limits,color)
assert(numel(limits)==2 && limits(1)<=limits(2));
caps=.072;
plot(ax,limits,[row row],'Color',color,'LineWidth',2);
plot(ax,[limits(1) limits(1)],[row-caps row+caps],'Color',color,'LineWidth',.8);
plot(ax,[limits(2) limits(2)],[row-caps row+caps],'Color',color,'LineWidth',.8);
end

