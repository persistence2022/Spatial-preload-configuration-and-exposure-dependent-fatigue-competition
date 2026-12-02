function validate_inputs(T,S)
assert(height(T)==63 && height(S)==36);
assert(all(T.retention>0 & T.retention<=1));
assert(all(T{:,{'main_D','side_D','weld_D','weld_normal_D'}}>0,'all'));
assert(all(S{:,{'main_D','side_D','weld_D'}}>0,'all'));
assert(all(isfinite(S{:,{'main_D','side_D','weld_D','all_bolt_D'}}),'all'),'Spatial accumulations must be finite');
assert(all(isfinite(T.C_saved)),'Saved competition index must be finite');
assert(all(isfinite(T{:,{'main_D','side_D','weld_D','weld_normal_D'}}),'all'));
assert(all(T.all_bolt_D==max(T.main_D,T.side_D)));assert(all(S.all_bolt_D==max(S.main_D,S.side_D)));
key=string(T.retention)+"|"+T.resistance+"|"+T.branch+"|"+T.loading_definition;assert(numel(unique(key))==height(T));
key2=S.layout+"|"+S.resistance+"|"+S.weld_definition;assert(numel(unique(key2))==height(S));
assert(max(abs(log(T.all_bolt_D./T.weld_D)-T.C_saved))<1e-13);
end
