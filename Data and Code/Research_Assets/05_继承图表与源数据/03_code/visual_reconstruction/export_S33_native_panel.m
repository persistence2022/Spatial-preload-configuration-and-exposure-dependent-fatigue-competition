function export_S33_native_panel(r)
o=fullfile(r,'05_继承图表与源数据','07_reconstructed_results','FigS33');base=fullfile(o,'FigS33');h=openfig([base '.fig'],'invisible');h.Units='points';wh=h.Position(3:4);ts=findall(h,'type','text');a=[];for t=reshape(ts,1,[]),if ischar(t.String)&&strcmp(t.String,'Port 1'),a=ancestor(t,'axes');end,end;assert(~isempty(a));a.Units='normalized';items={};chs=flipud(a.Children);
for i=1:numel(chs)
 t=chs(i);q=struct('type',t.Type,'order',i);disp(t.Type);
 if strcmp(t.Type,'line')
  q.x=t.XData;q.y=t.YData;q.color=t.Color;q.width=t.LineWidth;q.linestyle=t.LineStyle;q.marker=t.Marker;q.markersize=t.MarkerSize;q.markerface=t.MarkerFaceColor;q.markeredge=t.MarkerEdgeColor;
 elseif strcmp(t.Type,'text')
  t.Units='data';q.text=t.String;q.position=t.Position;q.color=t.Color;q.fontsize=t.FontSize;q.horizontal=t.HorizontalAlignment;q.vertical=t.VerticalAlignment;q.fontweight=t.FontWeight;q.fontangle=t.FontAngle;q.rotation=t.Rotation;
 elseif strcmp(t.Type,'patch')
  q.x=t.XData;q.y=t.YData;q.facecolor=t.FaceColor;q.edgecolor=t.EdgeColor;q.width=t.LineWidth;q.linestyle=t.LineStyle;q.facealpha=t.FaceAlpha;
 elseif strcmp(t.Type,'rectangle')
  q.position=t.Position;q.facecolor=t.FaceColor;q.edgecolor=t.EdgeColor;q.width=t.LineWidth;q.linestyle=t.LineStyle;q.curvature=t.Curvature;
 else,error(['Unsupported diagram object ' t.Type]);end
 items{end+1}=q;
end
z=struct('source','FigS33.fig','width_pt',wh(1),'height_pt',wh(2),'axes_position',a.Position,'xlim',a.XLim,'ylim',a.YLim,'items',{items});f=fopen(fullfile(o,'S33_native_diagram_objects.json'),'w','n','UTF-8');fwrite(f,jsonencode(z),'char');fclose(f);
                                                                              
delete(a);print(h,fullfile(o,'S33_quantitative_panels.svg'),'-dsvg','-painters');close(h);
end
