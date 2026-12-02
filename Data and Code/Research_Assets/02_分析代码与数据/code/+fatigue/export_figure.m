function export_figure(f,out,name)
                                                                           
drawnow;f.Units='centimeters';sz=f.Position(3:4);assert(abs(sz(1)-18.3)<1e-10,'Publication canvas must be 183 mm');f.PaperUnits='centimeters';f.PaperSize=sz;f.PaperPosition=[0 0 sz];f.PaperPositionMode='manual';f.Renderer='painters';
savefig(f,fullfile(out,[name '.fig']));
print(f,fullfile(out,[name '.pdf']),'-dpdf','-painters');
print(f,fullfile(out,[name '.svg']),'-dsvg');
if ispc,print(f,fullfile(out,[name '.emf']),'-dmeta');end
py=getenv('FIGURE_PYTHON');if isempty(py),py='python';end
helper=fullfile(fileparts(fileparts(mfilename('fullpath'))),'finalize_vector_canvas.py');
cmd=sprintf('"%s" "%s" --pdf "%s" --emf "%s" --width-mm %.12g --height-mm %.12g',py,helper,fullfile(out,[name '.pdf']),fullfile(out,[name '.emf']),sz(1)*10,sz(2)*10);[status,msg]=system(cmd);assert(status==0,msg);
end
