function export_pdf_with_embedded_fonts(h,destination)
                                                                                  
                                                                                
anchor=annotation(h,'rectangle',[0 0 1 1],'FaceColor','none','Color','white','LineWidth',0.01,'Tag','pdf_canvas_anchor');
uistack(anchor,'bottom');
axes_handles=findall(h,'Type','axes');for item=reshape(axes_handles,1,[]),if isequal(item.Color,[1 1 1]),item.Color='none';end,end
legends=findall(h,'Type','legend');for item=reshape(legends,1,[]),uistack(item,'top');end
cleanup=onCleanup(@()delete(anchor));
exportgraphics(h,destination,'ContentType','vector','BackgroundColor','white');
end
