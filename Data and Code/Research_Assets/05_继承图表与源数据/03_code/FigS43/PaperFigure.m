classdef PaperFigure
    methods (Static)
        function f = create(heightCm)
            font = 'Times New Roman';
            assert(any(strcmp(listfonts,font)), 'The requested publication font is unavailable.');
            f = figure('Visible','off','Units','centimeters','Position',[2 2 18 heightCm], ...
                'Color','w','Renderer','painters','InvertHardcopy','off',...
                'PaperPositionMode','auto','DefaultTextFontName',font,'DefaultTextFontSize',8);
        end

        function ax = axes(f, position, letter, labelX, labelY)
            ax = axes(f,'Position',position,'FontName','Times New Roman','FontSize',8,...
                'TitleFontSizeMultiplier',1,'LabelFontSizeMultiplier',1,'Box','off','Layer','top',...
                'TickDir','out','TickLength',[.012 .015],'LineWidth',.6,'XColor',[.15 .17 .20],...
                'YColor',[.15 .17 .20],'GridColor',[.78 .81 .83],'GridAlpha',.40);
            hold(ax,'on');
            text(ax,labelX,labelY,['(' letter ')'],'Units','normalized','FontSize',10,...
                'FontWeight','bold','Clipping','off','Tag','ManuscriptPanel');
        end

        function p = colors()
            p.blue = [0 .35 .64]; p.gray = [.38 .43 .46]; p.green = [.02 .46 .36];
            p.orange = [.82 .34 .08]; p.ink = [.15 .17 .20]; p.guide = [.62 .67 .71];
        end

        function h = legend(ax, artists, labels, location, columns)
            h = legend(ax,artists,labels,'Location',location,'NumColumns',columns,...
                'FontName','Times New Roman','FontSize',8,'Box','off','Interpreter','tex');
            h.ItemTokenSize = [12 8];
        end

        function h = dot(ax, x, y, color, marker, fill, varargin)
            h = plot(ax,x,y,'LineStyle','none','Color',color,...
                'Marker',marker,'MarkerEdgeColor',color,'MarkerFaceColor',fill,...
                'MarkerSize',4.2,'LineWidth',.85,varargin{:});
        end

        function h = interval(ax,x,y,lo,hi,color,marker)
            assert(all(isfinite([x(:);y(:);lo(:);hi(:)])) && all(lo<=y & y<=hi));
            h = errorbar(ax,x,y,y-lo,hi-y,'LineStyle','none','CapSize',5,'Color',color,...
                'Marker',marker,'MarkerSize',4.0,'MarkerFaceColor','w','LineWidth',.8);
        end

        function h = hinterval(ax,x,y,lo,hi,color,marker)
                                                                           
            assert(all(isfinite([x(:);y(:);lo(:);hi(:)])) && all(lo<=x & x<=hi));
            h = errorbar(ax,x,y,x-lo,hi-x,'horizontal','LineStyle','none','CapSize',5,...
                'Color',color,'Marker',marker,'MarkerSize',4.0,'MarkerFaceColor','w','LineWidth',.8);
        end

        function export(f,folder,stem,expectedAxes,d)
            exts = [".fig",".svg",".pdf",".png","_data.mat"];
            base = string(fullfile(folder,stem));
            have = isfile(base+exts);
            if all(have)
                PaperFigure.verify(base,stem,expectedAxes,d);
                return
            end
            assert(~any(have), 'Incomplete exports occupy this output path.');
            drawnow;
            save(base+"_data.mat",'d','-v7');
            savefig(f,base+".fig");
            print(f,char(base+".svg"),'-dsvg','-painters');
            border = annotation(f,'rectangle',[.001 .001 .998 .998],...
                'EdgeColor','w','FaceColor','none','LineWidth',.1);
            exportgraphics(f,char(base+".pdf"),'ContentType','vector','BackgroundColor','white');
            delete(border);
            print(f,char(base+".png"),'-dpng','-r300');
            PaperFigure.verify(base,stem,expectedAxes,d);
        end

        function verify(base,stem,expectedAxes,d)
            reopened = openfig(base+".fig",'invisible');
            closing = onCleanup(@() close(reopened)); %#ok<NASGU>
            axesHandles = findobj(reopened,'Type','axes');
            label = findobj(reopened,'Type','text','Tag','ManuscriptPanel');
            assert(numel(axesHandles)==expectedAxes && numel(label)==expectedAxes);
            assert(all(strcmp({axesHandles.FontName},'Times New Roman')) && all([axesHandles.FontSize]==8));
            assert(all(arrayfun(@(ax) isempty(ax.Title.String) && ...
                ax.XLabel.FontSize==8 && ax.YLabel.FontSize==8,axesHandles)));
            assert(all(strcmp({label.FontWeight},'bold')) && all([label.FontSize]==10));
            assert(all(strcmp({label.FontName},'Times New Roman')));
            assert(isequal(sort(string({label.String})),string(compose("(%c)",'a':char('a'+expectedAxes-1)))));
            candidates = [findobj(reopened,'Type','line'); findobj(reopened,'Type','errorbar')];
            editable = candidates(find(arrayfun(@(h) ~isempty(h.YData) && all(isfinite(h.YData)),candidates),1));
            assert(~isempty(editable));
            old = editable.YData; editable.YData = old + 1;
            assert(isequal(editable.YData,old+1)); editable.YData=old;
            restored = load(base+"_data.mat",'d');
            assert(isequaln(restored.d,d));
            fprintf('%s MATLAB R%s reopened %d axes; native data edit probe passed.\n',stem,version('-release'),expectedAxes);
        end
    end
end

