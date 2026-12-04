function count=render_reconstructed(root)
                                                                  
if nargin<1,root=fileparts(mfilename('fullpath'));end
addpath(fullfile(root,'code'));
[status,raw]=system(sprintf('powershell -NoProfile -ExecutionPolicy Bypass -File "%s"',fullfile(root,'code','resource_gate.ps1')));assert(status==0);gate=jsondecode(raw);assert(gate.physical_used_percent<=85);
fatigue.writejson(fullfile(root,'results','formal','visual_reconstruction_resource_gate.json'),gate);
Q=rt(root,'preload_pairs');P=rt(root,'spatial_pairs');U=rt(root,'cases');I=rt(root,'interaction');W=rt(root,'weld_definition');H=rt(root,'stress_test');A=rt(root,'branches');B=rt(root,'mean_model_bounds');
global VC;VC=struct('main',[0 89 163]/255,'side',[97 110 117]/255,'weld',[5 117 92]/255,'contact',[209 87 20]/255,'phase',[122 81 149]/255,'ink',[.15 .15 .15]);
set(groot,'defaultAxesFontName','Times New Roman','defaultTextFontName','Times New Roman','defaultAxesFontSize',8,'defaultAxesLabelFontSizeMultiplier',1,'defaultTextFontSize',8,'defaultAxesLineWidth',.65,'defaultLineLineWidth',1.25,'defaultLineMarkerSize',3.5,'defaultFigureColor','w');
out=fullfile(root,'figures');codes=table;

                                                                         
                                                                          
z=Q(Q.weld_definition=="sector",:);z=sortrows(z,{'resistance','exposure','branch'});labs=labelQ(z);
f=canvas(181);a=axat(f,[.22 .12 .34 .80]);
v=[z.log_main,z.minus_log_weld,z.envelope_shift,z.delta_C];matrix(a,v,labs,{'Main','-Weld','Envelope','Total'},[-6 6],true);xlabel(a,'Logarithmic contributions');tag(a,'a');cbar(a,'Signed log contribution');
a=axat(f,[.70 .41 .27 .22]);hold(a,'on');for j=1:3,r=["EC3","F1","W3"];zz=Q(Q.resistance==r(j),:);plot(a,zz.Gmain,zz.Gbolt,'LineStyle','none','Marker',mark(j),'Color',rescolor(j));end
set(a,'XScale','log','YScale','log');refline(a,[.9 500],[.9 500]);xlim(a,[.8 500]);ylim(a,[.8 12]);xlabel(a,'Main-bolt damage gain');ylabel(a,'All-bolt damage gain');legend8(a,{'EC3','F1','W3'},'northoutside',3);tag(a,'c');
a=axat(f,[.70 .10 .27 .22]);hold(a,'on');for j=1:3,r=["EC3","F1","W3"];zz=Q(Q.resistance==r(j),:);plot(a,zz.Gbolt,zz.Gweld,'LineStyle','none','Marker',mark(j),'Color',rescolor(j));end
set(a,'XScale','log','YScale','log');refline(a,[.85 8],[.85 8]);xlim(a,[.85 8]);ylim(a,[.85 2]);xlabel(a,'All-bolt damage gain');ylabel(a,'Weld damage gain');tag(a,'d');
a=axat(f,[.70 .73 .27 .20]);hold(a,'on');zz=sortrows(U(U.resistance=="EC3"&U.branch=="actual_path"&U.weld_definition=="sector",:),'retention');vals=[zz.main zz.side zz.weld];cc=[VC.main;VC.side;VC.weld];for j=1:3,plot(a,zz.retention,vals(:,j),'LineStyle','none','Marker',mark(j),'Color',cc(j,:));end;set(a,'YScale','log');ylim(a,[min(vals(:))*.75 1e-4]);xticks(a,[.3 .6 1]);xlim(a,[.2 1.1]);xlabel(a,'Nominal main-bolt preload ratio');ylabel(a,'Finite-block fatigue damage');legend8(a,{'Main','Side','Weld'},'northoutside',3);tag(a,'b');
finish(f,out,'F20_envelope_decomposition');writeview(z,labs,out,'F20_condition_map');

                                                                       
                                                                                
z=sortrows(P,{'resistance','weld_definition'});labs=labelSpatial(z);f=canvas(110);
a=axat(f,[.20 .15 .29 .78]);hold(a,'on');for k=1:height(z),plot(a,[z.C45(k) z.C225(k)],[k k],'-','Color',[.72 .72 .72],'LineWidth',.85);end
plot(a,z.C45,1:height(z),'o','Color',VC.main,'LineStyle','none');plot(a,z.C225,1:height(z),'s','Color',VC.phase,'LineStyle','none');set(a,'YDir','reverse','YTick',1:height(z),'YTickLabel',labs);ylim(a,[.4 height(z)+.6]);xline(a,0,':','LineWidth',.65,'Color',VC.side,'HandleVisibility','off');xlim(a,[-2.3 1]);xlabel(a,'Competition index, {\it C}');legend8(a,{'','45°','225°'},'northoutside',2);delete(findobj(a,'Type','legend'));legend8handles(a,[findobj(a,'Marker','o');findobj(a,'Marker','s')],{'45°','225°'});tag(a,'a');
a=axat(f,[.57 .15 .13 .78]);hold(a,'on');plot(a,z.minimum_worst_absolute_C_error,1:height(z),'o','Color',VC.main,'LineStyle','none');set(a,'YDir','reverse','YTick',[]);ylim(a,[.4 height(z)+.6]);xlim(a,[0 .5]);xlabel(a,{'Minimax','absolute error'});tag(a,'b');
a=axat(f,[.78 .15 .18 .78]);v=zeros(height(z),3);for k=1:height(z),for j=1:3,pop=["main_D","side_D","weld_D"];bb=B(B.resistance==z.resistance(k)&B.weld_definition==z.weld_definition(k)&B.response==pop(j),:);assert(height(bb)==1);v(k,j)=bb.minimax_multiplicative_factor;end,end
matrix(a,log10(v),strings(height(z),1),{'Main','Side','Weld'},[0 log10(4)],false);for k=1:height(z),for j=1:3,text(a,j,k,sprintf('%.3f',v(k,j)),'HorizontalAlignment','center','FontSize',8);end,end;xlabel(a,{'Minimax multiplicative','error factor'});tag(a,'c');finish(f,out,'F21_nominal_state_identifiability');writeview(z,labs,out,'F21_condition_map');

                                                                           
                                                                           
f=canvas(170);routeList=["actual_pm5_block|actual_path","source_counts|ascending","source_counts|descending","equal_bin|ascending","equal_bin|descending","extreme_support_excursion|ascending","extreme_support_excursion|descending"];
keys=unique(U(:,{'retention','exposure','branch'}),'rows','stable');keys=sortrows(keys,{'retention','exposure','branch'});ll=labelStates(keys);allc=zeros(21,6);
for k=1:21,for j=1:3,rr=["EC3","F1","W3"];for d=1:2,wd=["sector","normal"];zz=U(U.retention==keys.retention(k)&U.exposure==keys.exposure(k)&U.branch==keys.branch(k)&U.resistance==rr(j)&U.weld_definition==wd(d),:);assert(height(zz)==1);allc(k,2*j-2+d)=zz.C;end,end,end
a=axat(f,[.24 .16 .39 .76]);matrix(a,allc,ll,{'EC3 S','EC3 N','F1 S','F1 N','W3 S','W3 N'},[-4 4],true);xtickangle(a,40);xlabel(a,'Competition index, {\it C}');tag(a,'a');
for j=1:2,a=axat(f,[.76 .60-.43*(j-1) .21 .29]);rr=["F1","W3"];v=zeros(7,3);for k=1:7,parts=split(routeList(k),'|');for n=1:3,rv=[.3 .6 1];zz=I(I.resistance==rr(j)&I.retention==rv(n)&I.exposure==parts(1)&I.branch==parts(2)&I.weld_definition=="sector",:);assert(height(zz)==1);v(k,n)=zz.difference_in_differences;end,end
matrix(a,v,routeLabels(routeList),{'0.30','0.60','1.00'},[-2.1 2.1],true);xlabel(a,{'Nominal preload ratio',char(rr(j)+" interaction")});tag(a,char('b'+j-1));end
finish(f,out,'F22_resistance_exposure_interaction');

                                                                         
                                                                           
f=canvas(145);keys=unique(W(:,{'retention','exposure','branch'}),'rows','stable');keys=sortrows(keys,{'retention','exposure','branch'});labs=labelStates(keys);v=zeros(height(keys),3);fl=false(size(v));
for k=1:height(keys),for j=1:3,rr=["EC3","F1","W3"];zz=W(W.retention==keys.retention(k)&W.exposure==keys.exposure(k)&W.branch==keys.branch(k)&W.resistance==rr(j),:);assert(height(zz)==1);v(k,j)=zz.delta_C;fl(k,j)=zz.flip;end,end
a=axat(f,[.24 .13 .31 .80]);definitionMatrix(a,v,fl,W,keys,labs);xlabel(a,'Definition shift and group transition');tag(a,'a');
a=axat(f,[.69 .59 .27 .32]);n=[sum(W.C_sector<0&W.C_normal<0),sum(W.C_sector<0&W.C_normal>0);sum(W.C_sector>0&W.C_normal<0),sum(W.C_sector>0&W.C_normal>0)];matrix(a,n,{'Sector weld','Sector bolt'},{'Normal weld','Normal bolt'},[0 63],true);xlabel(a,'Controlling-group transition');tag(a,'b');
a=axat(f,[.69 .15 .27 .32]);hold(a,'on');zz=W(W.flip==1,:);[~,ord]=sort(zz.C_sector);zz=zz(ord,:);for k=1:height(zz),plot(a,[zz.C_sector(k),zz.C_normal(k)],[k k],'-','Color',VC.weld,'LineWidth',.85);end;plot(a,zz.C_sector,1:height(zz),'o','Color',VC.weld,'LineStyle','none');plot(a,zz.C_normal,1:height(zz),'s','Color',VC.main,'LineStyle','none');xline(a,0,':','LineWidth',.65);set(a,'YTick',[1 height(zz)]);ylim(a,[.4 height(zz)+.6]);xlabel(a,'Competition index, {\it C}');ylabel(a,'Changed-class entries');tag(a,'c');finish(f,out,'F23_weld_definition_sensitivity');writeview(keys,labs,out,'F23_condition_map');

                                                                            
                                                                             
f=canvas(145);keys=unique(U(:,{'retention','exposure','branch'}),'rows','stable');keys=sortrows(keys,{'retention','exposure','branch'});labs=labelStates(keys);v=zeros(height(keys),6);for k=1:height(keys),for j=1:3,rr=["EC3","F1","W3"];for d=1:2,wd=["sector","normal"];zz=U(U.retention==keys.retention(k)&U.exposure==keys.exposure(k)&U.branch==keys.branch(k)&U.resistance==rr(j)&U.weld_definition==wd(d),:);assert(height(zz)==1);v(k,2*j-2+d)=100*zz.margin;end,end,end
a=axat(f,[.24 .13 .39 .80]);matrix(a,v,labs,{'EC3 S','EC3 N','F1 S','F1 N','W3 S','W3 N'},[0 100],true);xtickangle(a,40);xlabel(a,'Relative bound at first possible tie (%)');tag(a,'a');
a=axat(f,[.77 .60 .20 .31]);s=sort(U.margin);plot(a,100*s,100*(1:height(U))/height(U),'-','Color',VC.main);xlim(a,[0 100]);ylim(a,[0 100]);xlabel(a,'Tie bound (%)');ylabel(a,'Related entries (%)');xline(a,10,':','LineWidth',.65);tag(a,'b');
a=axat(f,[.77 .16 .20 .31]);e=unique(H.epsilon);cnt=zeros(numel(e),3);for k=1:numel(e),zz=H(H.epsilon==e(k),:);cnt(k,:)=[sum(zz.robust_class=="weld"),sum(zz.robust_class=="bolt"),sum(zz.robust_class=="ambiguous")];end
bb=bar(a,1:numel(e),cnt,'stacked','BarWidth',.75);bb(1).FaceColor=VC.weld;bb(2).FaceColor=VC.main;bb(3).FaceColor=[.82 .82 .82];for k=1:3,bb(k).EdgeColor='none';end;xticks(a,1:numel(e));xticklabels(a,string(100*e));xlabel(a,'Assumed bound (%)');ylabel(a,'Related entries');ylim(a,[0 126]);legend8(a,{'Weld','Bolt','Unresolved'},'northoutside',3);tag(a,'c');finish(f,out,'F24_hypothetical_stability');writeview(keys,labs,out,'F24_condition_map');

                                                                           
                                                                            
z=sortrows(P,{'resistance','weld_definition'});labs=labelSpatial(z);f=canvas(108);a=axat(f,[.11 .19 .39 .71]);hold(a,'on');xlim(a,[.60 .91]);ylim(a,[-25 105]);patch(a,[.6 .91 .91 .6],[-25 -25 0 0],[.94 .97 .95],'EdgeColor','none','HandleVisibility','off');yline(a,0,':','LineWidth',.65,'HandleVisibility','off');
for k=1:height(z),ri=find(["EC3","F1","W3"]==z.resistance(k));plot(a,z.delta_C(k),100*(z.Gnode(k)-1),mark(ri),'Color',rescolor(ri),'LineStyle','none','MarkerFaceColor','w');off=4;if mod(k,2)==0,off=-5;end;text(a,z.delta_C(k)+.003,100*(z.Gnode(k)-1)+off,sprintf('%02d',k),'FontSize',8);end
xlabel(a,'Competition-index change after 180° rotation');ylabel(a,'Node-maximum damage change (%)');tag(a,'a');
a=axat(f,[.70 .19 .25 .71]);v=log10([z.Gside,z.Gweld,z.Gnode]);matrix(a,v,compose('%02d ',(1:height(z))')+labs,{'Side','Weld','Node'},[-.32 .32],false);for k=1:height(z),for j=1:3,gg=[z.Gside,z.Gweld,z.Gnode];text(a,j,k,sprintf('%.3f',gg(k,j)),'HorizontalAlignment','center','FontSize',8);end,end;xlabel(a,'225° / 45° damage ratio');tag(a,'b');cbar(a,'Log10 damage ratio');annotation(f,'textbox',[.56 .92 .41 .06],'String',sprintf('Main-bolt ratio is %.4f for all 12 conditions',z.Gmain(1)),'EdgeColor','none','FontName','Times New Roman','FontSize',8);finish(f,out,'F25_spatial_objectives');

                                                                        
                                                                    
f=canvas(113);routes=routeList;labs=strings(14,1);for k=1:7,labs(2*k-1)=routeLabels(routes(k))+" S";labs(2*k)=routeLabels(routes(k))+" N";end
for j=1:3,a=axat(f,[.21+.265*(j-1) .16 .205 .76]);v=zeros(14,3);rr=["EC3","F1","W3"];for k=1:7,pp=split(routes(k),'|');for d=1:2,wd=["sector","normal"];zz=Q(Q.resistance==rr(j)&Q.exposure==pp(1)&Q.branch==pp(2)&Q.weld_definition==wd(d),:);assert(height(zz)==1);v(2*k-2+d,:)=[zz.C060-zz.C100,zz.C030-zz.C060,zz.C030-zz.C100];end,end
ll=labs;if j>1,ll=strings(14,1);end;matrix(a,v,ll,{'1 to .6','.6 to .3','1 to .3'},[-2 2],true);xtickangle(a,30);xlabel(a,{'Discrete change in {\it C}',char(rr(j))});tag(a,char('a'+j-1));end
finish(f,out,'F26_discrete_preload_states');

                                                                        
                                                                         
f=canvas(158);keys=unique(A(:,{'retention','resistance','weld_definition'}),'rows','stable');keys=sortrows(keys,{'retention','resistance','weld_definition'});labs="{\it r}="+compose('%.1f',keys.retention)+" "+keys.resistance+" "+replace(keys.weld_definition,["sector","normal"],["S","N"]);fields=["delta_C","log_main_ratio","log_side_ratio","log_weld_ratio"];lim=[7 90 1 7];
for j=1:4,col=mod(j-1,2);rw=floor((j-1)/2);a=axat(f,[.25+.44*col .56-.46*rw .28 .37]);v=zeros(height(keys),3);for k=1:height(keys),for e=1:3,ex=["source_counts","equal_bin","extreme_support_excursion"];zz=A(A.retention==keys.retention(k)&A.resistance==keys.resistance(k)&A.weld_definition==keys.weld_definition(k)&A.exposure==ex(e),:);assert(height(zz)==1);v(k,e)=1000*zz.(fields(j));end,end
matrix(a,v,labs,{'Counts','Equal','Extremes'},[-lim(j) lim(j)],true);xl={'10^3 \Delta{\it C}','10^3 ln(main A/D)','10^3 ln(side A/D)','10^3 ln(weld A/D)'};xlabel(a,xl{j});tag(a,char('a'+j-1));end
finish(f,out,'F27_branch_mapping_scope');

                                                                        
                                              
G=mixtureData(root);fatigue.writecsvfull(G,fullfile(out,'F28_pointwise_spectrum_mixture_data.csv'));f=canvas(139);a=axat(f,[.12 .61 .82 .31]);hold(a,'on');g=selectG(G,.3,"descending","main","W3");g=sortrows(g,'lambda');valid=g.lambda<1 & g.lambda>.99;xx=1-g.lambda(valid);lo=g.pointwise_envelope(valid);hi=g.mix_of_endpoint_maxima(valid);patch(a,[xx;flipud(xx)],[lo;flipud(hi)],[.90 .93 .96],'EdgeColor','none','HandleVisibility','off');plot(a,xx,lo,'Color',VC.main);plot(a,xx,hi,'--','Color',VC.side,'LineWidth',.85);set(a,'XScale','log','YScale','log');xlabel(a,'Equal-bin weight fraction, 1 - {\it\lambda}');ylabel(a,'Damage per unit mapped exposure');legend8(a,{'Fixed-point envelope','Mixture of endpoint maxima'},'northoutside',2);tag(a,'a');
a=axat(f,[.12 .13 .36 .31]);hold(a,'on');labs={};for rr=["F1","W3"],for br=["ascending","descending"],g=selectG(G,.3,br,"main",rr);valid=g.lambda<1&g.lambda>.99;j=find(["EC3","F1","W3"]==rr);plot(a,1-g.lambda(valid),100*g.relative_overestimate(valid),'LineStyle',branchStyle(br),'Color',rescolor(j));labs{end+1}=char(rr+" "+shortBranch(br));end,end;set(a,'XScale','log');xlabel(a,'Equal-bin weight fraction, 1 - {\it\lambda}');ylabel(a,'Main-bolt overestimate (%)');legend8(a,labs,'northoutside',2);tag(a,'b');
a=axat(f,[.62 .13 .32 .31]);hold(a,'on');for br=["ascending","descending"],g=selectG(G,.3,br,"weld_normal","D");valid=g.lambda>.9;plot(a,g.lambda(valid),100*g.relative_overestimate(valid),'LineStyle',branchStyle(br),'Color',VC.weld);end;xlabel(a,'Source-count weight fraction, {\it\lambda}');ylabel(a,'Normal-weld overestimate (%)');legend8(a,{'Ascending','Descending'},'northoutside',2);tag(a,'c');finish(f,out,'F28_pointwise_spectrum_mixture');

                                                                         
                                                                   
G=readtable(fullfile(root,'data','three_group_mixture_grid.csv'),'TextType','string');V=readtable(fullfile(root,'data','continuous_weight_family_system_competition.csv'),'TextType','string');V.retention=str2double(replace(V.job,["kk_r030","kk_r060","kk_r100_service"],[".3",".6","1"]));assert(all(isfinite(V.retention)));f=canvas(169);wd=["weld","weld_normal"];
for j=1:2,a=axat(f,[.12+.48*(j-1) .66 .34 .26]);hold(a,'on');g=G(G.retention==.3&G.branch=="descending"&G.resistance=="W3"&G.weld_definition==wd(j)&G.equal_bin_fraction>0,:);plot(a,g.equal_bin_fraction,g.main./g.weld,'Color',VC.main);plot(a,g.equal_bin_fraction,g.side./g.weld,'--','Color',VC.side);yline(a,1,':','Color',VC.weld,'LineWidth',.65,'HandleVisibility','off');set(a,'XScale','log','YScale','log');xlabel(a,'Equal-bin weight fraction, 1 - {\it\lambda}');ylabel(a,'Bolt / weld damage');legend8(a,{'Main bolts','Side bolts'},'northoutside',2);text(a,.03,.08,char(replace(wd(j),["weld_normal","weld"],["Fixed normal","Sector search"])),'Units','normalized','FontSize',8);tag(a,char('a'+j-1));end
for j=1:3,a=axat(f,[.22+.255*(j-1) .13 .20 .40]);hold(a,'on');rr=["EC3","F1","W3"];z=V(V.resistance==rr(j),:);z=sortrows(z,{'retention','branch','weld_definition'});ll="{\it r}="+compose('%.1f',z.retention)+" "+shortBranch(z.branch)+" "+replace(z.weld_definition,["weld_normal","weld"],["N","S"]);for k=1:height(z),cc=VC.weld;if z.min_C(k)>0,cc=VC.main;end;plot(a,[z.min_C(k) z.max_C(k)],[k k],'-','Color',cc);plot(a,z.min_C(k),k,'o','Color',cc);plot(a,z.max_C(k),k,'s','Color',cc);end
set(a,'YDir','reverse','YTick',1:height(z));if j==1,yticklabels(a,ll);else,yticklabels(a,strings(height(z),1));end;ylim(a,[.4 height(z)+.6]);if j<3,xlim(a,[-3.7 .3]);else,xlim(a,[-.4 .12]);end;xline(a,0,':','LineWidth',.65);xlabel(a,{'Exact range of {\it C}',char(rr(j))});tag(a,char('c'+j-1));end;finish(f,out,'F29_point_and_group_competition');

                                                                        
                                                                           
E=rt(root,'selective_group_perturbations');N=rt(root,'selective_group_counts');C=rt(root,'three_group_identity');f=canvas(153);a=axat(f,[.12 .60 .36 .31]);hold(a,'on');patch(a,[-16 0 0 -16],[-4.1 -4.1 0 0],[.94 .98 .96],'EdgeColor','none');patch(a,[0 2 2 .6 0],[-4.1 -4.1 .6 .6 0],[.93 .96 .99],'EdgeColor','none');patch(a,[-16 0 .6 -16],[0 0 .6 .6],[.95 .95 .95],'EdgeColor','none');for j=1:3,pop=["main","side","weld"];cc=[VC.main;VC.side;VC.weld];z=C(C.controller==pop(j),:);plot(a,z.main_to_weld,z.side_to_weld,'o','Color',cc(j,:),'LineStyle','none','MarkerFaceColor',cc(j,:));end;xline(a,0,':','LineWidth',.65);yline(a,0,':','LineWidth',.65);plot(a,[0 .6],[0 .6],':','Color',VC.side,'LineWidth',.65);xlim(a,[-16 2]);ylim(a,[-4.1 .6]);xlabel(a,'ln(main / weld)');ylabel(a,'ln(side / weld)');tag(a,'a');
a=axat(f,[.68 .60 .28 .31]);models=["independent","main_only","side_only","weld_only","shared"];v=zeros(5,5);eg=[.01 .025 .05 .1 .2];for k=1:5,for j=1:5,z=N(N.model==models(k)&N.epsilon==eg(j),:);v(k,j)=z.ambiguous;end,end;matrix(a,v,{'All three','Main only','Side only','Weld only','Shared'},cellstr(string(100*eg)),[0 45],true);xlabel(a,'Assumed relative bound (%)');tag(a,'b');
a=axat(f,[.27 .13 .25 .35]);hold(a,'on');[~,ix]=sort(abs(U.C));ix=ix(1:12);ll=labelCases(U(ix,:));colors=[VC.ink;VC.main;VC.side;VC.weld];for j=1:4,for k=1:numel(ix),z=E(E.case_index==ix(k)&E.model==models(j)&E.epsilon==.1,:);plot(a,[z.C_lower z.C_upper],[k+.16*(j-2.5) k+.16*(j-2.5)],'-','Color',colors(j,:),'LineWidth',.85);end,end;xline(a,0,':','LineWidth',.65);set(a,'YTick',1:12,'YTickLabel',ll,'YDir','reverse');ylim(a,[.3 12.7]);xlabel(a,'Index interval at 10%');tag(a,'c');
a=axat(f,[.70 .16 .25 .29]);v=zeros(5,3);for k=1:5,z=N(N.model==models(k)&N.epsilon==.1,:);v(k,:)=[z.main_possible,z.side_possible,z.weld_possible];end;matrix(a,v,{'All three','Main only','Side only','Weld only','Shared'},{'Main','Side','Weld'},[0 126],true);xlabel(a,'Entries admitting group control');tag(a,'d');finish(f,out,'F30_selective_group_uncertainty');

                                                                           
                                                          
Pp=readtable(fullfile(root,'data','spectrum_distance_weights.csv'));G=readtable(fullfile(root,'data','spectrum_distance_response.csv'),'TextType','string');Sw=readtable(fullfile(root,'data','spectrum_distance_switches.csv'),'TextType','string');Gp=readtable(fullfile(root,'data','spectrum_distance_gap.csv'),'TextType','string');f=canvas(166);
a=axat(f,[.12 .65 .36 .28]);plot(a,1516*Pp.bin_fraction,Pp.source_cumulative,'Color',VC.main);hold(a,'on');plot(a,1516*Pp.bin_fraction,Pp.bin_fraction,'--','Color',VC.weld,'LineWidth',.85);set(a,'XScale','log');xlim(a,[1 1516]);ylim(a,[0 1.02]);xlabel(a,'Occupied bins, ranked by source weight');ylabel(a,'Cumulative normalized weight');legend8(a,{'Source count','Equal bin'},'northoutside',2);tag(a,'a');
a=axat(f,[.63 .65 .33 .28]);hold(a,'on');for j=1:3,rr=["EC3","F1","W3"];g=G(G.job=="kk_r030"&G.population=="main"&G.branch=="descending"&G.scenario==rr(j)&G.TV_from_source>0,:);g=sortrows(g,'TV_from_source');plot(a,g.TV_from_source,g.accumulation_over_source,'Color',rescolor(j));end;set(a,'XScale','log','YScale','log');xlabel(a,'Total variation from source weights');ylabel(a,'Main-bolt damage ratio');legend8(a,{'EC3','F1','W3'},'northoutside',3);tag(a,'b');
keys=unique(Sw(:,{'job','population','branch','scenario'}),'rows','stable');keys=sortrows(keys,{'job','population','scenario','branch'});ll=replace(keys.job,["kk_r030","kk_r060","kk_r100_service"],["0.3","0.6","1.0"])+" "+keys.scenario+" "+shortBranch(keys.branch);ll(keys.population~="main")=ll(keys.population~="main")+" N-weld";
a=axat(f,[.28 .12 .27 .40]);hold(a,'on');b=axat(f,[.69 .12 .27 .40]);hold(b,'on');for k=1:height(keys),z=Sw(Sw.job==keys.job(k)&Sw.population==keys.population(k)&Sw.branch==keys.branch(k)&Sw.scenario==keys.scenario(k),:);gg=Gp(Gp.job==keys.job(k)&Gp.population==keys.population(k)&Gp.branch==keys.branch(k)&Gp.scenario==keys.scenario(k),:);j=find(["EC3","F1","W3"]==keys.scenario(k));cc=VC.weld;if ~isempty(j),cc=rescolor(j);end;mk='o';if keys.branch(k)=="descending",mk='s';end;plot(a,z.TV_from_source,repmat(k,height(z),1),mk,'Color',cc,'LineStyle','none');if ~isempty(gg),plot(b,100*gg.max_relative_gap,repmat(k,height(gg),1),mk,'Color',cc,'LineStyle','none');end,end
for aa=[a b],set(aa,'XScale','log','YDir','reverse','YTick',1:height(keys));ylim(aa,[.3 height(keys)+.7]);end;yticklabels(a,ll);yticklabels(b,strings(height(keys),1));xlabel(a,'Total variation at point switch');xlabel(b,'Peak overestimate (%)');tag(a,'c');tag(b,'d');finish(f,out,'F31_weight_distance_and_migration');

integrated_spatial(root,P,B,out);integrated_stability(root,U,out);
count=14;fatigue.writejson(fullfile(root,'results','formal','visual_reconstruction_execution.json'),struct('passed',true,'MATLAB',version,'figures',count,'width_mm',183,'font_pt',8,'panel_pt',9,'primary_line_pt',1.25,'auxiliary_line_pt',.85,'axis_reference_line_pt',.65,'marker_pt',3.5,'new_FE_jobs',0,'scope','Visual restructuring of verified deterministic evaluations. No input or scientific result replacement.'));
end

function t=rt(root,n),t=readtable(fullfile(root,'results','formal',[n '.csv']),'TextType','string');end
function f=canvas(h),f=figure('Visible','off','Units','centimeters','Position',[2 2 18.3 h/10],'Color','w','Renderer','painters');end
function a=axat(f,p),a=axes(f,'Position',p,'FontName','Times New Roman','FontSize',8,'LineWidth',.65,'TickDir','out','Box','off');end
function tag(a,c),text(a,0,1.035,['(' c ')'],'Units','normalized','VerticalAlignment','bottom','FontName','Times New Roman','FontSize',9,'FontWeight','bold','BackgroundColor','w','Margin',.3,'Tag','PanelLabel');end
function c=rescolor(k),global VC;cc=[VC.main;VC.side;VC.contact];c=cc(k,:);end
function c=mark(k),mm={'o','s','^'};c=mm{k};end
function s=branchStyle(b),s='-';if b=="descending",s='--';end,end
function r=shortBranch(r),r=replace(r,["ascending","descending","actual_path"],["A","D","B"]);end
function x=routeLabels(x),x=replace(x,["actual_pm5_block|actual_path","source_counts|ascending","source_counts|descending","equal_bin|ascending","equal_bin|descending","extreme_support_excursion|ascending","extreme_support_excursion|descending"],["Block","Counts A","Counts D","Equal A","Equal D","Extremes A","Extremes D"]);end
function x=labelQ(z),x=z.resistance+" "+routeLabels(z.exposure+"|"+z.branch);end
function x=labelStates(z),x="{\it r}="+compose('%.1f',z.retention)+" "+routeLabels(z.exposure+"|"+z.branch);end
function x=shortDef(x),x=replace(x,["weld_DNV_sector","weld_DNV_normal","weld_IIW_sector","weld_IIW_normal"],["D-S","D-N","I-S","I-N"]);end
function x=labelSpatial(z),x=z.resistance+" "+shortDef(z.weld_definition);end
function x=labelCases(z),x=compose('%.1f',z.retention)+" "+z.resistance+" "+replace(z.exposure,["source_counts","equal_bin","extreme_support_excursion","actual_pm5_block"],["Cnt","Eq","Ext","Blk"])+" "+shortBranch(z.branch)+" "+replace(z.weld_definition,["sector","normal"],["S","N"]);end
function refline(a,x,y),plot(a,x,y,'--','Color',[.55 .55 .55],'LineWidth',.65,'HandleVisibility','off');end
function legend8(a,s,loc,n),p=a.Position;l=legend(a,s,'Location',loc,'NumColumns',n,'Box','off','FontName','Times New Roman','FontSize',8);l.ItemTokenSize=[12 6];a.Position=p;end
function legend8handles(a,h,s),p=a.Position;l=legend(a,h,s,'Location','northoutside','NumColumns',2,'Box','off','FontName','Times New Roman','FontSize',8);l.ItemTokenSize=[12 6];a.Position=p;end
function g=selectG(G,r,b,p,s),g=G(G.retention==r&G.branch==b&G.population==p&G.scenario==s,:);end
function matrix(a,v,yl,xl,lim,annotate)
global VC;hold(a,'on');[nr,nc]=size(v);assert(all(isfinite(v),'all'));a.Tag='EvidenceMatrix';a.UserData=struct('matrix_values',v,'row_labels',string(yl),'column_labels',string(xl));cm=diverging(256);if lim(1)==0,cm=ones(256,3)+(VC.contact-ones(1,3)).*linspace(0,1,256)';end;colormap(a,cm);clim(a,lim);
for r=1:nr,for c=1:nc,t=(v(r,c)-lim(1))/diff(lim);ix=1+round(255*min(1,max(0,t)));cc=cm(ix,:);patch(a,[c-.48 c+.48 c+.48 c-.48],[r-.47 r-.47 r+.47 r+.47],cc,'EdgeColor','none');if annotate,st=valfmt(v(r,c));tc=VC.ink;if min(cc)<.25&&mean(cc)<.50,tc=[1 1 1];end;text(a,c,r,st,'HorizontalAlignment','center','VerticalAlignment','middle','Color',tc,'FontSize',8);end,end,end
set(a,'YDir','reverse','XTick',1:nc,'XTickLabel',xl,'YTick',1:nr,'YTickLabel',yl,'TickLength',[0 0]);xlim(a,[.5 nc+.5]);ylim(a,[.5 nr+.5]);box(a,'off');
end
function s=valfmt(v),if v==0,s='0';elseif v==fix(v)&&abs(v)>=1,s=sprintf('%d',v);elseif abs(v)<.001,s=sprintf('%.2e',v);else,s=sprintf('%.4f',v);end,end
function cm=diverging(n),a=[0 89 163]/255;b=[1 1 1];c=[209 87 20]/255;h=floor(n/2);cm=[a+(b-a).*linspace(0,1,h)';b+(c-b).*linspace(0,1,n-h)'];end
function cbar(a,label),p=a.Position;lims=clim(a);cm=colormap(a);a.Position=[p(1) p(2)+.12 p(3) p(4)-.12];c=axes(a.Parent,'Position',[p(1) p(2)-.01 p(3) .025],'FontName','Times New Roman','FontSize',8,'LineWidth',.65,'TickDir','out');hold(c,'on');n=64;for k=1:n,x=lims(1)+(k-1)*diff(lims)/n;patch(c,[x x+diff(lims)/n x+diff(lims)/n x],[0 0 1 1],cm(round(1+(k-.5)*(size(cm,1)-1)/n),:),'EdgeColor','none');end;xlim(c,lims);ylim(c,[0 1]);yticks(c,[]);xlabel(c,label);end
function writeview(z,labs,out,name),z.display_condition=labs;fatigue.writecsvfull(z,fullfile(out,[name '.csv']));end
function finish(f,out,n)
drawnow;allax=findall(f,'Type','axes');for a=allaxisrow(allax),a.FontName='Times New Roman';a.FontSize=8;a.LabelFontSizeMultiplier=1;a.XLabel.FontSize=8;a.YLabel.FontSize=8;a.LineWidth=.65;a.TickDir='out';end
alllines=findall(f,'Type','line');for l=allaxisrow(alllines),l.MarkerSize=3.5;end
fatigue.export_figure(f,out,n);close(f);
end
function v=allaxisrow(x),v=reshape(x,1,[]);end
function G=mixtureData(root)
S=readtable(fullfile(root,'data','pointwise_weight_mixture_envelope_segments.csv'),'TextType','string');Z=readtable(fullfile(root,'data','pointwise_weight_mixture_envelope_summary.csv'),'TextType','string');G=table;
for k=1:height(Z),z=Z(k,:);s=S(S.job==z.job&S.branch==z.branch&S.population==z.population&S.scenario==z.scenario,:);assert(height(s)==z.active_segments);lam=unique([0;1;(1-logspace(-8,0,301))';s.lambda_start;s.lambda_end]);y=(1-lam)*s.normalized_equal'+lam*s.normalized_source';[actual,ix]=max(y,[],2);upper=(1-lam)*max(s.normalized_equal)+lam*max(s.normalized_source);g=table(repmat(z.job,numel(lam),1),repmat(s.retention(1),numel(lam),1),repmat(z.branch,numel(lam),1),repmat(z.population,numel(lam),1),repmat(z.scenario,numel(lam),1),lam,actual,upper,(upper-actual)./actual,ix,'VariableNames',{'job','retention','branch','population','scenario','lambda','pointwise_envelope','mix_of_endpoint_maxima','relative_overestimate','active_segment'});G=[G;g];end
end

function definitionMatrix(a,v,fl,W,keys,labs)
global VC;assert(all(round(v,4)==round(v(:,1),4),'all'));hold(a,'on');a.Tag='DefinitionTransitionMatrix';a.UserData=struct('shift_by_resistance',v,'flips',fl,'row_labels',labs);
for k=1:size(v,1)
 c=[1 1 1]+(VC.contact-[1 1 1])*v(k,1)/.42;patch(a,[.52 1.48 1.48 .52],[k-.47 k-.47 k+.47 k+.47],c,'EdgeColor','none');text(a,1,k,sprintf('%.4f',v(k,1)),'HorizontalAlignment','center','FontSize',8);
 for j=1:3,rr=["EC3","F1","W3"];z=W(W.retention==keys.retention(k)&W.exposure==keys.exposure(k)&W.branch==keys.branch(k)&W.resistance==rr(j),:);c1=VC.weld;c2=VC.weld;t1='W';t2='W';if z.C_sector>0,c1=VC.main;t1='B';end;if z.C_normal>0,c2=VC.main;t2='B';end;x=j+1;patch(a,[x-.48 x x x-.48],[k-.47 k-.47 k+.47 k+.47],.80+.20*c1,'EdgeColor','none');patch(a,[x x+.48 x+.48 x],[k-.47 k-.47 k+.47 k+.47],.80+.20*c2,'EdgeColor','none');text(a,x,k,[t1 char(8594) t2],'HorizontalAlignment','center','FontSize',8);end
end
set(a,'YDir','reverse','XTick',1:4,'XTickLabel',{'\Delta{\it C}','EC3','F1','W3'},'YTick',1:numel(labs),'YTickLabel',labs,'TickLength',[0 0]);xlim(a,[.5 4.5]);ylim(a,[.5 numel(labs)+.5]);
end


function integrated_spatial(root,P,B,out)
                                                                         
                                                                         
global VC;z=sortrows(P,{'resistance','weld_definition'});labs=compose('%02d ',(1:height(z))')+labelSpatial(z);f=canvas(182);
a=axat(f,[.18 .57 .31 .35]);hold(a,'on');for k=1:height(z),plot(a,[z.C45(k) z.C225(k)],[k k],'-','Color',[.72 .72 .72],'LineWidth',.85);end
h1=plot(a,z.C45,1:height(z),'o','Color',VC.main,'LineStyle','none');h2=plot(a,z.C225,1:height(z),'s','Color',VC.phase,'LineStyle','none');set(a,'YDir','reverse','YTick',1:height(z),'YTickLabel',labs);ylim(a,[.4 height(z)+.6]);xlim(a,[-2.3 1]);xline(a,0,':','LineWidth',.65,'Color',VC.side,'HandleVisibility','off');xlabel(a,'Competition index, {\it C}');legend8handles(a,[h1;h2],{'45°','225°'});tag(a,'a');
a=axat(f,[.68 .57 .28 .35]);v=log10([z.Gside,z.Gweld,z.Gnode]);matrix(a,v,compose('%02d',(1:height(z))'),{'Side','Weld','Node'},[-.32 .32],false);vv=[z.Gside,z.Gweld,z.Gnode];for k=1:height(z),for j=1:3,text(a,j,k,sprintf('%.3f',vv(k,j)),'HorizontalAlignment','center','FontSize',8);end,end;xlabel(a,'225° / 45° damage ratio');tag(a,'b');text(a,.5,1.13,sprintf('Main-bolt ratio = %.4f for all rows',z.Gmain(1)),'Units','normalized','HorizontalAlignment','center','FontSize',8);
a=axat(f,[.12 .13 .37 .31]);hold(a,'on');xlim(a,[.60 .93]);ylim(a,[-27 108]);patch(a,[.6 .93 .93 .6],[-27 -27 0 0],[.94 .97 .95],'EdgeColor','none','HandleVisibility','off');yline(a,0,':','LineWidth',.65,'HandleVisibility','off');
dx=[-.005 -.007 .005 -.009 -.007 .005 .006 .005 .005 .005 .005 .005];dy=[6 -7 -7 6 8 -7 -5 7 5 -7 5 5];
for k=1:height(z),ri=find(["EC3","F1","W3"]==z.resistance(k));plot(a,z.delta_C(k),100*(z.Gnode(k)-1),mark(ri),'Color',rescolor(ri),'LineStyle','none','MarkerFaceColor','w');text(a,z.delta_C(k)+dx(k),100*(z.Gnode(k)-1)+dy(k),sprintf('%02d',k),'FontSize',8);end
xlabel(a,'Competition-index change, \Delta{\it C}');ylabel(a,'Node-maximum damage change (%)');tag(a,'c');
a=axat(f,[.68 .13 .28 .31]);v=zeros(height(z),3);v(:,1)=z.minimum_worst_absolute_C_error;for k=1:height(z),for j=2:3,pop=["main_D","side_D","weld_D"];bb=B(B.resistance==z.resistance(k)&B.weld_definition==z.weld_definition(k)&B.response==pop(j),:);assert(height(bb)==1);v(k,j)=bb.minimax_multiplicative_factor;end,end
matrix(a,zeros(size(v)),compose('%02d',(1:height(z))'),{'Absolute {\it C} error','Side factor','Weld factor'},[0 1],false);for k=1:height(z),for j=1:3,text(a,j,k,sprintf('%.4f',v(k,j)),'HorizontalAlignment','center','FontSize',8);end,end;xlabel(a,'Minimum worst-case prediction error');tag(a,'d');
bm=B(B.response=="main_D",:);assert(max(bm.minimax_multiplicative_factor)-min(bm.minimax_multiplicative_factor)<1e-12);text(a,.5,1.13,sprintf('Main-bolt factor = %.4f for all rows',bm.minimax_multiplicative_factor(1)),'Units','normalized','HorizontalAlignment','center','FontSize',8);
finish(f,out,'M14_spatial_information_and_design_objectives');writeview(z,labs,out,'M14_condition_map');
end

function integrated_stability(root,U,out)
global VC;N=rt(root,'selective_group_counts');C=rt(root,'three_group_identity');f=canvas(181);
keys=unique(U(:,{'retention','exposure','branch'}),'rows','stable');keys=sortrows(keys,{'retention','exposure','branch'});labs=labelStates(keys);v=zeros(height(keys),6);for k=1:height(keys),for j=1:3,rr=["EC3","F1","W3"];for d=1:2,wd=["sector","normal"];z=U(U.retention==keys.retention(k)&U.exposure==keys.exposure(k)&U.branch==keys.branch(k)&U.resistance==rr(j)&U.weld_definition==wd(d),:);assert(height(z)==1);v(k,2*j-2+d)=100*z.margin;end,end,end
a=axat(f,[.24 .14 .39 .78]);matrix(a,v,labs,{'EC3 S','EC3 N','F1 S','F1 N','W3 S','W3 N'},[0 100],true);xtickangle(a,40);xlabel(a,'Relative bound at first possible tie (%)');tag(a,'a');
a=axat(f,[.78 .72 .20 .20]);hold(a,'on');patch(a,[-16 0 0 -16],[-4.1 -4.1 0 0],[.94 .98 .96],'EdgeColor','none');patch(a,[0 2 2 .6 0],[-4.1 -4.1 .6 .6 0],[.93 .96 .99],'EdgeColor','none');patch(a,[-16 0 .6 -16],[0 0 .6 .6],[.95 .95 .95],'EdgeColor','none');for j=1:3,pop=["main","side","weld"];cc=[VC.main;VC.side;VC.weld];z=C(C.controller==pop(j),:);plot(a,z.main_to_weld,z.side_to_weld,'o','Color',cc(j,:),'LineStyle','none','MarkerFaceColor',cc(j,:));end;xline(a,0,':','LineWidth',.65);yline(a,0,':','LineWidth',.65);plot(a,[0 .6],[0 .6],':','Color',VC.side,'LineWidth',.65);xlim(a,[-16 2]);ylim(a,[-4.1 .6]);xlabel(a,'ln(main / weld)');ylabel(a,'ln(side / weld)');tag(a,'b');
models=["independent","main_only","side_only","weld_only","shared"];names={'All three','Main only','Side only','Weld only','Shared'};eg=[.01 .025 .05 .1 .2];v=zeros(5,5);for k=1:5,for j=1:5,z=N(N.model==models(k)&N.epsilon==eg(j),:);assert(height(z)==1);v(k,j)=z.ambiguous;end,end
a=axat(f,[.78 .41 .20 .19]);matrix(a,v,names,cellstr(string(100*eg)),[0 45],true);xlabel(a,{'Unresolved entries','Assumed relative bound (%)'});tag(a,'c');
v=zeros(5,3);for k=1:5,z=N(N.model==models(k)&N.epsilon==.1,:);v(k,:)=[z.main_possible,z.side_possible,z.weld_possible];end
a=axat(f,[.78 .12 .20 .18]);matrix(a,v,names,{'Main','Side','Weld'},[0 126],true);xlabel(a,{'Entries admitting control','Relative bound of 10%'});tag(a,'d');
finish(f,out,'M22_three_group_stability_and_selective_perturbations');writeview(keys,labs,out,'M22_condition_map');
end
