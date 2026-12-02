function R=analyze(T,S,cfg)
U=table;P=table;Q=table;I=table;W=table;H=table;B=table;A=table;
for k=1:height(T)
 a=T(k,:);
 for v=1:2
  if v==1,wd="sector";w=a.weld_D;else,wd="normal";w=a.weld_normal_D;end
  c=log(a.all_bolt_D/w);margin=abs(a.all_bolt_D-w)/(a.all_bolt_D+w);
  U=[U;table(a.retention,a.resistance,a.branch,a.loading_definition,wd,a.main_D,a.side_D,w,c,margin,'VariableNames',{'retention','resistance','branch','exposure','weld_definition','main','side','weld','C','margin'})]; %#ok<AGROW>
 end
 c1=log(a.all_bolt_D/a.weld_D);c2=log(a.all_bolt_D/a.weld_normal_D);
 W=[W;table(a.retention,a.resistance,a.branch,a.loading_definition,c1,c2,c2-c1,sign(c1)~=sign(c2),'VariableNames',{'retention','resistance','branch','exposure','C_sector','C_normal','delta_C','flip'})]; %#ok<AGROW>
end
for k=find(U.retention==1)'
 a=U(k,:);b=U(U.retention==.3 & U.resistance==a.resistance & U.branch==a.branch & U.exposure==a.exposure & U.weld_definition==a.weld_definition,:);
 m=U(U.retention==.6 & U.resistance==a.resistance & U.branch==a.branch & U.exposure==a.exposure & U.weld_definition==a.weld_definition,:);assert(height(b)==1 && height(m)==1);
 gm=b.main/a.main;gs=b.side/a.side;gb=max(b.main,b.side)/max(a.main,a.side);gw=b.weld/a.weld;
 lm=log(gm);lw=-log(gw);shield=log(gb/gm);dc=b.C-a.C;assert(abs(dc-lm-lw-shield)<2e-13);
 nonmono=~((a.C<=m.C && m.C<=b.C)||(a.C>=m.C && m.C>=b.C));
 Q=[Q;table(a.resistance,a.branch,a.exposure,a.weld_definition,a.C,m.C,b.C,gm,gs,gb,gw,lm,lw,shield,dc,sign(a.C)~=sign(b.C),nonmono,'VariableNames',{'resistance','branch','exposure','weld_definition','C100','C060','C030','Gmain','Gside','Gbolt','Gweld','log_main','minus_log_weld','envelope_shift','delta_C','flip','nonmonotonic'})]; %#ok<AGROW>
end
for k=find(S.layout=="weak_45_deg")'
 a=S(k,:);b=S(S.layout=="weak_225_deg" & S.resistance==a.resistance & S.weld_definition==a.weld_definition,:);assert(height(b)==1);
 ca=log(a.all_bolt_D/a.weld_D);cb=log(b.all_bolt_D/b.weld_D);d=cb-ca;
 P=[P;table(a.resistance,a.weld_definition,ca,cb,d,abs(d)/2,d*d/4,b.main_D/a.main_D,b.side_D/a.side_D,b.weld_D/a.weld_D,max([b.main_D b.side_D b.weld_D])/max([a.main_D a.side_D a.weld_D]),'VariableNames',{'resistance','weld_definition','C45','C225','delta_C','minimum_worst_absolute_C_error','minimum_mean_squared_C_error','Gmain','Gside','Gweld','Gnode'})]; %#ok<AGROW>
 for g=["main_D","side_D","weld_D"]
  dl=log(b.(g)/a.(g));B=[B;table(a.resistance,a.weld_definition,g,dl,abs(dl)/2,exp(abs(dl)/2),'VariableNames',{'resistance','weld_definition','response','log_ratio','minimum_worst_log_error','minimax_multiplicative_factor'})]; %#ok<AGROW>
 end
end
for k=1:height(U)
 a=U(k,:);
 for e=reshape(cfg.hypothetical_relative_perturbations,1,[])
  lo=a.C+log((1-e)/(1+e));hi=a.C-log((1-e)/(1+e));cl="ambiguous";if lo>0,cl="bolt";elseif hi<0,cl="weld";end
  H=[H;table(k,e,lo,hi,cl,'VariableNames',{'case_index','epsilon','C_lower','C_upper','robust_class'})]; %#ok<AGROW>
 end
end
                                                                     
                                                                          
                                                                
for k=find(U.resistance~="EC3")'
 a=U(k,:);base=U(U.retention==a.retention & U.resistance=="EC3" & U.branch==a.branch & U.exposure==a.exposure & U.weld_definition==a.weld_definition,:);
 anchor=U(U.retention==a.retention & U.resistance==a.resistance & U.exposure=="actual_pm5_block" & U.weld_definition==a.weld_definition,:);
 anchor0=U(U.retention==a.retention & U.resistance=="EC3" & U.exposure=="actual_pm5_block" & U.weld_definition==a.weld_definition,:);
 assert(height(base)==1 && height(anchor)==1 && height(anchor0)==1);
 shift=a.C-base.C;fixed=anchor.C-anchor0.C;
 I=[I;table(a.retention,a.resistance,a.branch,a.exposure,a.weld_definition,shift,fixed,shift-fixed,'VariableNames',{'retention','resistance','branch','exposure','weld_definition','relative_to_EC3','block_reference_shift','difference_in_differences'})]; %#ok<AGROW>
end
for k=find(U.branch=="descending")'
 a=U(k,:);b=U(U.branch=="ascending" & U.retention==a.retention & U.resistance==a.resistance & U.exposure==a.exposure & U.weld_definition==a.weld_definition,:);assert(height(b)==1);
 A=[A;table(a.retention,a.resistance,a.exposure,a.weld_definition,a.C,b.C,b.C-a.C,log(b.main/a.main),log(b.side/a.side),log(b.weld/a.weld),'VariableNames',{'retention','resistance','exposure','weld_definition','Cdesc','Casc','delta_C','log_main_ratio','log_side_ratio','log_weld_ratio'})]; %#ok<AGROW>
end
R=struct('cases',U,'preload_pairs',Q,'spatial_pairs',P,'mean_model_bounds',B,'interaction',I,'weld_definition',W,'stress_test',H,'branches',A);
end
