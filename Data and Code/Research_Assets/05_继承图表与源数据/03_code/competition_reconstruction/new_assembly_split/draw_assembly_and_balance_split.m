function draw_assembly_and_balance_split
                                                                               
assert(strcmp(version('-release'),'2024b'));
out=fileparts(mfilename('fullpath'));
src=fullfile(out,'source_assembly_and_equilibrium.fig');
source=openfig(src,'invisible'); clean=onCleanup(@()close(source)); %#ok<NASGU>
dataSource=fullfile(out,'assembly_and_residuals_source_data.mat');
assert(isfile(dataSource),'Packaged assembly data are required');
data=load(dataSource);
letters='a':'k'; sourceAxes=gobjects(1,11);
for j=1:11
    label=findall(source,'Type','text','String',['(' letters(j) ')']);
    assert(numel(label)==1);sourceAxes(j)=ancestor(label,'axes');
end
assert(numel(unique(sourceAxes))==11);
names={'Fig_assembly_and_contact_support','Supp_assembly_six_component_equilibrium'};
groups={1:4,5:11}; heights=[14.5 17.5];
positions={ [.125 .61 .335 .285;.625 .61 .335 .285;.125 .18 .335 .285;.625 .18 .335 .285], ...
 [.105 .735 .225 .16;.425 .735 .225 .16;.745 .735 .225 .16; ...
  .105 .435 .225 .16;.425 .435 .225 .16;.745 .435 .225 .16;.125 .115 .845 .17]};
review=struct('new_FE_solve',false,'source_figure',src,'matlab_release',version('-release'),'figure_checks',[]);
for g=1:2
    group=groups{g}; base=fullfile(out,names{g});
    assert(~isfile([base '.fig']),'Existing target must be preserved.');
    f=figure('Visible','off','Color','w','Units','centimeters','Position',[2 2 18 heights(g)], ...
      'DefaultTextFontName','Times New Roman','DefaultTextFontSize',8,'InvertHardcopy','off');
    set(f,'PaperUnits','centimeters','PaperSize',[18 heights(g)],'PaperPosition',[0 0 18 heights(g)],'PaperPositionMode','manual');
    axs=gobjects(numel(group),1); before=cell(numel(group),1);
    for j=1:numel(group)
        original=sourceAxes(group(j)); before{j}=linePayload(original);
        ax=copyobj(original,f);axs(j)=ax;
        set(ax,'Units','normalized','Position',positions{g}(j,:),'FontName','Times New Roman','FontSize',8.5, ...
            'TitleFontSizeMultiplier',1,'LabelFontSizeMultiplier',1,'LooseInset',[.03 .03 .03 .03]);
        set(ax.XLabel,'FontName','Times New Roman','FontSize',8.5);
        set(ax.YLabel,'FontName','Times New Roman','FontSize',8.5);
        assert(isempty(ax.Title.String));
        label=findall(ax,'Type','text','String',['(' letters(group(j)) ')']);
        x=-.20;if g==2 && j<=6,x=-.28;elseif g==2,x=-.105;end
        set(label,'String',['(' char('a'+j-1) ')'],'Units','normalized','Position',[x 1.12 0], ...
            'FontName','Times New Roman','FontSize',10,'FontWeight','bold','Clipping','off');
        if g==1 && j<=2
            xlabel(ax,'Nominal preload ratio, {\it r}','Interpreter','tex','FontSize',8.5);
        elseif g==1
            xlabel(ax,'Saved state','FontSize',8.5);
        end
        if g==2 && j<=6
            c={'{\it F}_x','{\it F}_y','{\it F}_z','{\it M}_x','{\it M}_y','{\it M}_z'};
            unit='N';if j>3,unit='N m';end
            ylabel(ax,[c{j} ' residual (' unit ')'],'Interpreter','tex','FontSize',8.5);
        elseif g==2
            set(ax,'XTickLabel',{'{\it F}_x','{\it F}_y','{\it F}_z','{\it M}_x','{\it M}_y','{\it M}_z'});
        end
        assert(isequal(before{j},linePayload(ax)),'Copied data changed.');
    end
    if g==1,legax=axs(3);else,legax=axs(1);end
    h=gobjects(3,1); markers={'s','^','o'};
    for k=1:3
       h(k)=findobj(legax,'Type','line','Marker',markers{k});
    end
    lg=legend(legax,h,{'{\it r} = 0.30','{\it r} = 0.60','{\it r} = 1.00'}, ...
       'Orientation','horizontal','Box','off','AutoUpdate','off','FontName','Times New Roman','FontSize',8.5);
    set(lg,'Units','normalized','Position',[.27 .025 .48 .025]);
                                                                                  
    f.UserData=struct('source',src,'source_panels',letters(group),'payload', {before});
    savefig(f,[base '.fig']);
    print(f,[base '.svg'],'-dsvg','-painters');
    border=annotation(f,'rectangle',[.001 .001 .998 .998],'EdgeColor','w','LineWidth',.1);
    exportgraphics(f,[base '.pdf'],'ContentType','vector','BackgroundColor','white');delete(border);
    print(f,[base '.png'],'-dpng','-r400');
    close(f);
    z=openfig([base '.fig'],'invisible');
    seen=0;lines=0;numeric=0;
    for j=1:numel(group)
       lb=findall(z,'Type','text','String',['(' char('a'+j-1) ')']);assert(numel(lb)==1);
       ax=ancestor(lb,'axes');after=linePayload(ax);
       assert(isequal(after,before{j}),'Saved/reopened plotting words changed.');
       seen=seen+1;lines=lines+numel(after);numeric=numeric+sum(arrayfun(@(u)numel(u.x_hex)+numel(u.y_hex),after));
       assert(strcmp(ax.FontName,'Times New Roman') && ax.FontSize==8.5);
       assert(isempty(ax.Title.String));
    end
    q=findobj(z,'Type','line');v=q(1).YData;q(1).YData=v+1;assert(isequal(q(1).YData,v+1));q(1).YData=v;
    close(z);
    review.figure_checks=[review.figure_checks;struct('stem',names{g},'source_panels',letters(group), ...
       'new_panels',char('a'+(0:numel(group)-1)),'panel_count',seen,'line_objects',lines, ...
       'numeric_words',numeric,'data_word_exact',true,'native_reopen_and_editability_pass',true, ...
       'canvas_mm',[180 heights(g)*10])]; %#ok<AGROW>
end
save(fullfile(out,'assembly_and_residuals_source_data.mat'),'-struct','data','-v7');
fid=fopen(fullfile(out,'native_figure_object_readback.json'),'w','n','UTF-8');fwrite(fid,jsonencode(review,PrettyPrint=true),'char');fclose(fid);
disp(jsonencode(review));
end

function payload=linePayload(ax)
q=findobj(ax,'Type','line');payload=struct('x_hex',{},'y_hex',{},'marker',{},'line_style',{});
for k=1:numel(q)
  payload(k)=struct('x_hex',{cellstr(num2hex(q(k).XData(:)))},'y_hex',{cellstr(num2hex(q(k).YData(:)))}, ...
     'marker',q(k).Marker,'line_style',q(k).LineStyle); %#ok<AGROW>
end
end
