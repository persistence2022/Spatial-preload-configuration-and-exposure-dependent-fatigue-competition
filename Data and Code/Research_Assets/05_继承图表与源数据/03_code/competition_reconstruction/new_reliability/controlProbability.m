function result=controlProbability(utilization,capacityCV,logCapacityCorrelation)
                                                                           
                                                                        
                                                                            
                                                                        
arguments
    utilization (1,:) double {mustBeFinite,mustBeNonnegative}
    capacityCV (1,1) double {mustBeFinite,mustBeNonnegative}
    logCapacityCorrelation (1,1) double {mustBeFinite,mustBeNonnegative} = 0
end
n=numel(utilization);assert(n>=2,'reliability:Groups','At least two groups required.');
assert(logCapacityCorrelation<=1,'reliability:Correlation','Common log-capacity correlation must be in [0,1].');
                                                                       
positive=find(utilization>0);p=zeros(1,n);
if capacityCV<=1,variance=log1p(capacityCV^2);else,variance=2*log(capacityCV)+log1p((1/capacityCV)^2);end
if variance==0||logCapacityCorrelation==1||numel(positive)<=1
    winners=utilization==max(utilization);p=double(winners)/sum(winners);
    result=struct('probabilities',p,'sum_error',abs(sum(p)-1),'capacity_cv',capacityCV,...
        'log_capacity_correlation',logCapacityCorrelation,...
        'tie_probability',double(sum(winners)>1),'tie_rule','Exact deterministic ties allocated equally; tie event also reported',...
        'zero_utilization_groups',find(utilization==0),'method','deterministic ranking or finite-precision zero-variance limit');return
end
sigmaFull=sqrt(variance);s=sigmaFull*sqrt(1-logCapacityCorrelation);
mu=-.5*variance;u=utilization(positive);umax=max(u);
                                                                          
m=log(u)-log(umax);near=u>umax/2;m(near)=log1p((u(near)-umax)/umax);
Phi=@(q).5*erfc(-q/sqrt(2));phi=@(q)exp(-q.^2/2)/sqrt(2*pi);
if numel(positive)==2
    first=Phi((m(1)-m(2))/(sqrt(2)*s));p(positive)=[first 1-first];
else
for k=1:numel(positive)
    others=setdiff(1:numel(positive),k);
    p(positive(k))=integral(@integrand,-10,10,'AbsTol',1e-11,'RelTol',1e-9);
end
end
assert(abs(sum(p)-1)<1e-7,'reliability:Partition','Integration probabilities do not partition control.');
result=struct('probabilities',p,'sum_error',abs(sum(p)-1),'capacity_cv',capacityCV,...
    'log_capacity_mean',mu,'log_capacity_standard_deviation',sigmaFull,'independent_log_component_standard_deviation',s,...
    'log_capacity_correlation',logCapacityCorrelation,'tie_probability',0,'zero_utilization_groups',find(utilization==0),...
    'method','Common Gaussian log component cancels; one-dimensional quadrature over independent remaining components; normal tails beyond10 SD <1.6e-23');
    function value=integrand(z)
        value=phi(z);
        for h=others,value=value.*Phi(z+(m(k)-m(h))/s);end
    end
end
