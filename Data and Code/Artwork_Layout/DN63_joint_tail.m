function [joint, fine, coarse] = DN63_joint_tail()
base = fileparts(fileparts(mfilename('fullpath')));
data = fullfile(base,'Research_Assets','05_继承图表与源数据','02_source_data','FigS13','source_data','Fig_DN63_paired_capacity_data.mat');
a = load(data,'d','P','v');
q = a.d.inputs(strcmp({a.d.inputs.bolt},a.v.bolt) & strcmp({a.d.inputs.weld_view},a.v.weld_view));
assert(isscalar(q) && a.v.cv == 0.025 && a.v.rho == 0)
assert(all(q.cycle1>0) && all(q.cycle2>0))
C = [q.cycle1(:) q.cycle2(:)];
s = sqrt(log1p(a.v.cv^2));
coarse = conditionalDiagonal(C,s,2000);
fine = conditionalDiagonal(C,s,4000);
assert(all(abs(coarse./fine-1)<1e-11))
joint = a.P;
assert(all(abs(diag(joint)-fine)<1e-12))
joint(1,1) = fine(1);
assert(abs(sum(joint(:))-1)<1e-12)
end

function p = conditionalDiagonal(C,s,N)
z = linspace(-40,40,N+1);
weight = ones(1,N+1);
weight(2:2:end-1) = 4;
weight(3:2:end-2) = 2;
weight = weight.*exp(-z.^2/2)/sqrt(2*pi)*(80/(3*N));
p = zeros(3,1);
for g = 1:3
    threshold = max(log(C(setdiff(1:3,g),:)./C(g,:)),[],2)/s;
    survival = 0.5*erfc((z+threshold)/sqrt(2));
    p(g) = sum(weight.*prod(survival,1));
end
end
