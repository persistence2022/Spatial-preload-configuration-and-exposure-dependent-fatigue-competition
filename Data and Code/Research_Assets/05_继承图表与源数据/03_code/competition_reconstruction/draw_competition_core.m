function draw_competition_core()
                                                                   
                                                                              
here=fileparts(mfilename('fullpath'));
in=jsondecode(fileread(fullfile(here,'source_data','figure_data_and_word_readback.json')));
hier=jsondecode(fileread(fullfile(here,'source_data','hierarchical_competition_result.json')));
out=fullfile(here,'new_quantitative'); if ~isfolder(out),mkdir(out);end
blue=[0 .35 .64]; green=[.02 .46 .36]; grey=[.38 .43 .46]; orange=[.82 .34 .08];
ink=[.09 .16 .21]; pale=[.91 .94 .96];
D=in.main_side_weld_damage; r=in.nominal_preload(:)';
assert(isequal(r,[1 .6 .3]) && all(D(:)>0));
B=max(D(:,1:2),[],2); C=log(B./D(:,3));
assert(max(abs(C-in.competition_index(:)))<1e-14);
P=in.first_positive_share_main_contact; N=in.negative_share_main_contact;
F=canvas(180/25.4,4.0);
a=axs(F,[.095 .23 .36 .65]); b=axs(F,[.60 .23 .36 .65]);
for j=1:2
    ax=[a b]; ax=ax(j); vals=P; if j==2,vals=N;end
    yline(ax,0,'-','Color',grey,'LineWidth',.65,'HandleVisibility','off');
    yline(ax,1,':','Color',grey,'LineWidth',.65,'HandleVisibility','off');
    for k=1:3
        h1=plot(ax,[k-.12 k-.12],[0 vals(k,1)],'-','Color',blue,'LineWidth',2.0);
        h2=plot(ax,[k+.12 k+.12],[0 vals(k,2)],'-','Color',orange,'LineWidth',2.0);
        plot(ax,k-.12,vals(k,1),'o','MarkerSize',7,'MarkerFaceColor',blue,'MarkerEdgeColor','white','LineWidth',.6,'Tag',sprintf('moment_%d_%d_main',j,k));
        plot(ax,k+.12,vals(k,2),'s','MarkerSize',6.4,'MarkerFaceColor',orange,'MarkerEdgeColor','white','LineWidth',.6,'Tag',sprintf('moment_%d_%d_contact',j,k));
        text(ax,k-.12,vals(k,1)+.045,sprintf('%.3f',vals(k,1)),'HorizontalAlignment','center','VerticalAlignment','bottom','FontSize',7.2,'Color',blue);
        dy=.04; va='bottom'; if vals(k,2)<0,dy=-.045;va='top';end
        text(ax,k+.12,vals(k,2)+dy,sprintf('%.3f',vals(k,2)),'HorizontalAlignment','center','VerticalAlignment',va,'FontSize',7.2,'Color',orange);
    end
    set(ax,'XLim',[.5 3.5],'XTick',1:3,'XTickLabel',{'1.00','0.60','0.30'},'YLim',[-.42 1.48],'YTick',[-.25 0 .25 .5 .75 1 1.25]);
    xlabel(ax,'Nominal main-bolt preload ratio, {\it r}');
    if j==1,ylabel(ax,'Signed projected moment share');end
    text(ax,.6,1.36,sprintf('{\\it q} = %+d',5*(3-2*j)),'FontSize',9,'FontWeight','normal');
end
legend(a,[h1 h2],{'Main-flange bolts','Contact'},'Box','off','Orientation','horizontal','Position',[.29 .935 .44 .05]);
panel(F,'a',.025,.92);panel(F,'b',.53,.92);
annotation(F,'textbox',[.06 .035 .90 .09],'String','Same free body and reference origin; signed projections preserve the opposing contact contribution.',...
 'EdgeColor','none','HorizontalAlignment','center','FontName','Times New Roman','FontSize',8,'Color',grey);
saveall(F,fullfile(out,'Fig_directional_load_transfer'));

F=canvas(180/25.4,5.75);
a=axs(F,[.105 .60 .355 .32]); b=axs(F,[.62 .60 .34 .32]);
c=axs(F,[.13 .12 .33 .32]); d=axs(F,[.62 .12 .34 .32]);
lo=2e-6;hi=4e-5;
set(a,'XScale','log','YScale','log','XLim',[lo hi],'YLim',[lo hi]);
patch(a,[lo lo hi],[lo hi hi],[.94 .97 .995],'EdgeColor','none','HandleVisibility','off');
patch(a,[lo hi hi],[lo lo hi],[.93 .97 .955],'EdgeColor','none','HandleVisibility','off');
plot(a,[lo hi],[lo hi],'-','Color',grey,'LineWidth',.8,'HandleVisibility','off');
text(a,2.55e-6,2.8e-5,'Bolt control','Color',blue,'FontSize',8.5);
text(a,1.45e-5,2.6e-6,'Weld control','Color',green,'FontSize',8.5);
mk={'o','^','s'}; ed=[grey;orange;blue];
for k=1:3
    plot(a,D(k,3),B(k),mk{k},'MarkerFaceColor',ed(k,:),'MarkerEdgeColor','white','MarkerSize',7,'LineWidth',.6,'Tag',sprintf('pair_%d',k));
end
text(a,7.2e-6,6.3e-6,'{\it r} = 1.00','HorizontalAlignment','center','FontSize',8);
plot(a,[1.26e-5 9e-6],[4.1e-6 5.9e-6],'-','Color',grey,'LineWidth',.5,'HandleVisibility','off');
text(a,2.9e-5,5.2e-6,'0.60','HorizontalAlignment','center','FontSize',8,'Color',orange);
plot(a,[1.55e-5 2.5e-5],[4.1e-6 5e-6],'-','Color',orange,'LineWidth',.5,'HandleVisibility','off');
text(a,2.35e-5,3.2e-5,'0.30','FontSize',8,'Color',blue);
xlabel(a,'Weld damage, {\it D}_{\rm w}');ylabel(a,'All-bolt damage, {\it D}_{\rm b}');
set(a,'XTick',[2e-6 1e-5 4e-5],'YTick',[2e-6 1e-5 4e-5],...
 'XTickLabel',{'2\times10^{-6}','10^{-5}','4\times10^{-5}'},'YTickLabel',{'2\times10^{-6}','10^{-5}','4\times10^{-5}'});a.XMinorTick='off';a.YMinorTick='off';
set(b,'YScale','log','YLim',[4e-8 5e-5],'XLim',[.55 3.45],'XTick',1:3,'XTickLabel',{'1.00','0.60','0.30'});
colors=[blue;grey;green]; marks={'o','s','^'};
for k=1:3
    hb(k)=plot(b,(1:3)+.13*(k-2),D(:,k),marks{k},'MarkerFaceColor',colors(k,:),'MarkerEdgeColor','white','MarkerSize',6,'LineWidth',.6,'Tag',sprintf('group_%d',k)); %#ok<AGROW>
end
ylabel(b,'Maximum fatigue damage, {\it D}');xlabel(b,'Nominal main-bolt preload ratio, {\it r}');
b.YMinorTick='off';
legend(b,hb,{'Main','Side','Weld'},'Box','off','Orientation','horizontal','FontSize',7.5,'Position',[.61 .945 .36 .025]);

G=[D(3,1)/D(1,1), B(3)/B(1), D(3,3)/D(1,3),D(3,2)/D(1,2)];
set(c,'XScale','log','XLim',[.5 1000],'YLim',[.5 4.5],'YTick',1:4,'YTickLabel',{'Side bolts','Weld toes','All bolts','Main bolts'},'XTick',[1 10 100 1000]);
xline(c,1,':','Color',grey,'HandleVisibility','off');cc=[blue;blue;green;grey];
for k=1:4
    y=5-k;plot(c,[1 G(k)],[y y],'-','Color',cc(k,:),'LineWidth',1.4,'HandleVisibility','off');
    plot(c,G(k),y,'o','MarkerFaceColor',cc(k,:),'MarkerEdgeColor','white','MarkerSize',6.5,'Tag',sprintf('gain_%d',k));
    text(c,G(k)*1.23,y,sprintf('%.3g',G(k)),'VerticalAlignment','middle','FontSize',8,'Color',cc(k,:));
end
xlabel(c,'Damage ratio, {\it D}(0.30)/{\it D}(1.00)');
c.XMinorTick='off';c.YGrid='off';c.XGrid='on';

CM=log(D(:,1)./D(:,3)); H=log(B./D(:,1));
assert(max(abs(CM+H-C))<1e-14);
for k=1:3
    plot(d,[CM(k) C(k)],[k k],'-','Color',pale*.9,'LineWidth',7,'HandleVisibility','off');
end
hcm=plot(d,CM,1:3,'o','MarkerFaceColor','white','MarkerEdgeColor',blue,'LineWidth',1.1,'MarkerSize',6,'Tag','C_main');
hcb=plot(d,C,1:3,'d','MarkerFaceColor',blue,'MarkerEdgeColor',blue,'MarkerSize',6,'Tag','C_all');
xline(d,0,':','Color',grey,'HandleVisibility','off');
set(d,'XLim',[-6 .9],'YLim',[.5 3.5],'YTick',1:3,'YTickLabel',{'1.00','0.60','0.30'},'YDir','reverse','XTick',[-6 -4 -2 0]);
for k=1:2,text(d,(CM(k)+C(k))/2,k-.15,sprintf('{\\it h} = %.2f',H(k)),'HorizontalAlignment','center','FontSize',8);end
text(d,-1.4,3.27,'{\it h} = 0','FontSize',8);
xlabel(d,'Log damage ratio relative to welds');ylabel(d,'Nominal main-bolt preload ratio, {\it r}');
legend(d,[hcm hcb],{'Main / weld','All bolts / weld'},'Box','off','Orientation','horizontal','FontSize',7.3,'Position',[.61 .463 .36 .04]);
panel(F,'a',.03,.95);panel(F,'b',.535,.95);panel(F,'c',.03,.475);panel(F,'d',.535,.475);
saveall(F,fullfile(out,'Fig_bolt_weld_competition_hierarchy'));
                                                       
check=openfig(fullfile(out,'Fig_directional_load_transfer.fig'),'invisible');
for j=1:2
 v=P;if j==2,v=N;end
 for k=1:3
  for z=1:2
   role='main';if z==2,role='contact';end
   h=findobj(check,'Tag',sprintf('moment_%d_%d_%s',j,k,role));
   assert(isscalar(h) && isequal(h.YData,v(k,z)));
  end
 end
end
close(check);
check=openfig(fullfile(out,'Fig_bolt_weld_competition_hierarchy.fig'),'invisible');
for k=1:3
 h=findobj(check,'Tag',sprintf('pair_%d',k));assert(isequal(h.XData,D(k,3)) && isequal(h.YData,B(k)));
 h=findobj(check,'Tag',sprintf('group_%d',k));assert(isequal(h.YData(:),D(:,k)));
end
for k=1:4,h=findobj(check,'Tag',sprintf('gain_%d',k));assert(isequal(h.XData,G(k)));end
h=findobj(check,'Tag','C_main');assert(isequal(h.XData(:),CM));
h=findobj(check,'Tag','C_all');assert(isequal(h.XData(:),C));close(check);
res=struct('raw_damage',D,'all_bolt_max',B,'competition_index',C,'amplification_main_all_weld_side',G,...
 'C_main',CM,'H',H,'new_fe_solve',false,'intermediate_preloads_inferred',false,...
 'source_weld_population','13 toes, 95 stations, 5-degree direction scan','resistance','EC3 / D','runtime',version,...
 'exact_saved_graphic_data_readback',true,'saved_values_checked',37);
ff=fopen(fullfile(out,'core_numeric_readback.json'),'w','n','UTF-8');fprintf(ff,'%s',jsonencode(res,'PrettyPrint',true));fclose(ff);
fprintf('COMPETITION_CORE_COMPLETE: 2 figures, archived 3 states, no FE solve.\n');

    function f=canvas(w,h)
        f=figure('Visible','off','Color','white','Units','inches','Position',[1 1 w h],...
          'PaperUnits','inches','PaperPosition',[0 0 w h],'PaperSize',[w h],'Renderer','painters',...
          'DefaultTextFontName','Times New Roman');
    end
    function ax=axs(f,p)
        ax=axes(f,'Position',p,'FontName','Times New Roman','FontSize',8,'TickDir','out','LineWidth',.65,...
          'Box','off','XColor',ink,'YColor',ink,'GridColor',[.87 .90 .92],'GridAlpha',1,'YGrid','on',...
          'YMinorGrid','off','XMinorGrid','off');
        hold(ax,'on');ax.Layer='top';
    end
    function panel(f,s,x,y)
        annotation(f,'textbox',[x y .055 .035],'String',['(' s ')'],'EdgeColor','none','Margin',0,...
          'FontName','Times New Roman','FontWeight','bold','FontSize',10,'Color',ink);
    end
    function saveall(f,base)
        drawnow;savefig(f,[base '.fig'],'compact');
        print(f,[base '.svg'],'-dsvg','-painters');
        exportgraphics(f,[base '_tight.pdf'],'ContentType','vector','BackgroundColor','white');
                                                                                                
        print(f,[base '.png'],'-dpng','-r300');close(f);
        read=openfig([base '.fig'],'invisible');
        tags=findobj(read,'-regexp','Tag','^(moment_|pair_|group_|gain_|C_)');assert(~isempty(tags));
        for z=1:numel(tags),assert(all(isfinite(tags(z).XData)) && all(isfinite(tags(z).YData)));end
        close(read);
    end
end
