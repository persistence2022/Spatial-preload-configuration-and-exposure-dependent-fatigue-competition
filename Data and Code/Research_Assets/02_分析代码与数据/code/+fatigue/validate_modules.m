function validate_modules()
                                                                                
B=2;W=3;e=.1;c=log(B/W);
corners=log([B*(1-e),B*(1-e),B*(1+e),B*(1+e)]./[W*(1-e),W*(1+e),W*(1-e),W*(1+e)]);
assert(abs(min(corners)-(c+log((1-e)/(1+e))))<1e-14);
assert(abs(max(corners)-(c-log((1-e)/(1+e))))<1e-14);
assert(abs(abs(B-W)/(B+W)-tanh(abs(c)/2))<1e-15);
y=[-3,1];mid=mean(y);assert(mean((y-mid).^2)==4 && max(abs(y-mid))==2);
main=[1 4];side=[3 2];weld=[5 8];allbolt=max(main,side);
dc=diff(log(allbolt./weld));dm=diff(log(main./weld));dh=diff(log(allbolt./main));assert(abs(dc-dm-dh)<1e-14);
end
