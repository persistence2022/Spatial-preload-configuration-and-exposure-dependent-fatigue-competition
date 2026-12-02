function validate_config(cfg)
e=cfg.hypothetical_relative_perturbations;
assert(isnumeric(e)&&isvector(e)&&~isempty(e)&&all(isfinite(e))&&all(e>=0&e<1),'Perturbations must be finite and satisfy 0 <= epsilon < 1');
assert(numel(unique(e))==numel(e),'Duplicate perturbation levels are not independent evaluations');
assert(isscalar(cfg.physical_memory_used_max_percent)&&isfinite(cfg.physical_memory_used_max_percent)&&cfg.physical_memory_used_max_percent>0&&cfg.physical_memory_used_max_percent<=85,'Memory gate cannot exceed the authorized 85 percent');
assert(isscalar(cfg.relative_implementation_tolerance)&&isfinite(cfg.relative_implementation_tolerance)&&cfg.relative_implementation_tolerance>0,'Implementation tolerance must be positive and finite');
assert(islogical(cfg.figures)&&isscalar(cfg.figures)&&islogical(cfg.force_recompute)&&isscalar(cfg.force_recompute),'Control flags must be logical scalars');
assert(isscalar(cfg.seed)&&isfinite(cfg.seed)&&cfg.seed==fix(cfg.seed)&&cfg.seed>=0,'Random seed must be a nonnegative integer');
end
