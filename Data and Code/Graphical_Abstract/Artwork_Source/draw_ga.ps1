param([string]$OutputDirectory=(Split-Path -Parent $PSScriptRoot),[string]$PowerPointPath='')
$ErrorActionPreference='Stop'
$src=$PSScriptRoot
$out=[System.IO.Path]::GetFullPath($OutputDirectory)
if(-not (Test-Path -LiteralPath $out)){New-Item -ItemType Directory -Path $out|Out-Null}
if(-not $PowerPointPath){
 $command=Get-Command POWERPNT.EXE -ErrorAction SilentlyContinue
 if($command){$PowerPointPath=$command.Source}
 foreach($key in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\POWERPNT.EXE','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\POWERPNT.EXE')){
  if(-not $PowerPointPath -and (Test-Path -LiteralPath $key)){$PowerPointPath=(Get-Item -LiteralPath $key).GetValue('')}
 }
}
if(-not $PowerPointPath -or -not (Test-Path -LiteralPath $PowerPointPath)){throw 'Microsoft PowerPoint executable not found. Supply -PowerPointPath.'}
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class GAApp {
 [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app);
 public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;}
}
'@
try{$app=[GAApp]::Get()}catch{
 Start-Process -FilePath $PowerPointPath -ArgumentList '/automation' -WindowStyle Hidden
 for($k=0;$k -lt 30;$k++){Start-Sleep -Milliseconds 500;try{$app=[GAApp]::Get();break}catch{}}
}
if($app.Name -ne 'Microsoft PowerPoint'){throw 'PowerPoint unavailable'}
$before=$app.Presentations.Count
$seedPath=Join-Path $src 'native_seed.pptx'
foreach($opened in @($app.Presentations)){if($opened.FullName -eq $seedPath){$opened.Saved=-1;$opened.Close()}}
Start-Sleep -Milliseconds 500
try{$app=[GAApp]::Get();$null=$app.Presentations.Count}catch{
 Start-Process -FilePath $PowerPointPath -ArgumentList '/automation' -WindowStyle Hidden
 for($k=0;$k -lt 30;$k++){Start-Sleep -Milliseconds 500;try{$app=[GAApp]::Get();$null=$app.Presentations.Count;break}catch{}}
}
$p=$app.Presentations.Open((Join-Path $src 'native_seed.pptx'),0,0,0)
$p.PageSetup.SlideWidth=1440;$p.PageSetup.SlideHeight=900
$s=$p.Slides.Item(1);$s.FollowMasterBackground=0;$s.Background.Fill.Solid();$s.Background.Fill.ForeColor.RGB=16777215
function RGB([string]$h){[Convert]::ToInt32($h.Substring(0,2),16)+256*[Convert]::ToInt32($h.Substring(2,2),16)+65536*[Convert]::ToInt32($h.Substring(4,2),16)}
function Text([string]$name,[string]$label,[single]$x,[single]$y,[single]$w,[single]$h,[single]$size=28,[string]$color='17364C',[bool]$bold=$false,[int]$align=1){
 $sh=$s.Shapes.AddTextbox(1,$x,$y,$w,$h);$sh.Name=$name
 $tf=$sh.TextFrame;$tf.MarginLeft=0;$tf.MarginRight=0;$tf.MarginTop=0;$tf.MarginBottom=0;$tf.AutoSize=0;$tf.WordWrap=0
 $tr=$tf.TextRange;$tr.Text=$label.Replace("`n","`r");$tr.Font.Name='Times New Roman';$tr.Font.NameAscii='Times New Roman';$tr.Font.NameFarEast='Times New Roman';$tr.Font.NameComplexScript='Times New Roman';$tr.Font.Size=$size;$tr.Font.Bold=$(if($bold){-1}else{0});$tr.Font.Color.RGB=RGB $color
 $tr.ParagraphFormat.Alignment=$align;$tr.ParagraphFormat.SpaceBefore=0;$tr.ParagraphFormat.SpaceAfter=0
 $sh.TextFrame2.AutoSize=0;$sh.Width=$w;$sh.Height=$h
 return $sh
}
function Line([string]$name,[single]$x1,[single]$y1,[single]$x2,[single]$y2,[string]$color='17364C',[single]$weight=2,[bool]$arrow=$false,[bool]$dash=$false){
 $sh=$s.Shapes.AddConnector(1,$x1,$y1,$x2,$y2);$sh.Name=$name;$sh.Line.ForeColor.RGB=RGB $color;$sh.Line.Weight=$weight
 if($arrow){$sh.Line.EndArrowheadStyle=3};if($dash){$sh.Line.DashStyle=4};return $sh
}
function Shape([string]$name,[int]$type,[single]$x,[single]$y,[single]$w,[single]$h,[string]$fill,[string]$stroke='FFFFFF',[single]$weight=0){
 $sh=$s.Shapes.AddShape($type,$x,$y,$w,$h);$sh.Name=$name;$sh.Fill.Solid();$sh.Fill.ForeColor.RGB=RGB $fill
 if($weight -eq 0){$sh.Line.Visible=0}else{$sh.Line.ForeColor.RGB=RGB $stroke;$sh.Line.Weight=$weight};return $sh
}
function GroupNative([string]$name,[object[]]$names){$s.Shapes.Range($names).Group().Name=$name}
function Polygon([string]$name,[object[]]$pts,[string]$color){
 $f=$s.Shapes.BuildFreeform(0,[single]$pts[0][0],[single]$pts[0][1])
 for($j=1;$j -lt $pts.Count;$j++){$f.AddNodes(0,0,[single]$pts[$j][0],[single]$pts[$j][1])}
 $f.AddNodes(0,0,[single]$pts[0][0],[single]$pts[0][1]);$sh=$f.ConvertToShape();$sh.Name=$name;$sh.Fill.Solid();$sh.Fill.ForeColor.RGB=RGB $color;$sh.Line.Visible=0;$sh.ZOrder(1);return $sh
}
function Pattern([string]$name,[double]$cx,[double]$cy,[int]$orientation){
 $names=@();$names+=@((Shape ($name+'_plate') 9 ($cx-74) ($cy-74) 148 148 'F0F3F5' '9CAAB3' 1.8).Name)
 $names+=@((Shape ($name+'_hole') 9 ($cx-36) ($cy-36) 72 72 'FFFFFF' '9CAAB3' 1.4).Name)
 $rows=Import-Csv (Join-Path $src 'preload_positions.csv') | Where-Object { $_.group -eq 'main' -and [int]$_.orientation_deg -eq $orientation }
 if($rows.Count -ne 24){throw '24 actual main-bolt positions required'}
 foreach($r in $rows){
  $angle=[double]$r.angle_deg*[math]::PI/180;$px=$cx+59*[math]::Cos($angle);$py=$cy-59*[math]::Sin($angle)
  $col=if([double]$r.command_N -lt 300000){'E69F00'}else{'617889'}
  $names+=@((Shape ($name+'_'+$r.bolt_id) 9 ($px-5.2) ($py-5.2) 10.4 10.4 $col).Name)
 }
 $names+=@((Text ($name+'_angle') ($orientation.ToString()+'°') ($cx-46) ($cy-19) 92 42 30 '17364C' $true 2).Name)
 GroupNative $name $names
}
function NativeSize([string]$name,[single]$x,[single]$y,[single]$w){
 $sh=$s.Shapes.Item($name);$sh.LockAspectRatio=-1;$sh.Width=$w;$sh.Left=$x;$sh.Top=$y;return $sh
}
function ChartBase($ch,[double]$xmin,[double]$xmax,[double]$xunit,[double]$ymin,[double]$ymax,[double]$yunit,[string]$xfmt,[string]$yfmt){
 $ch.HasTitle=$false;$ch.HasLegend=$false
 $ch.ChartArea.Format.Fill.Visible=0;$ch.ChartArea.Format.Line.Visible=0;$ch.PlotArea.Format.Fill.Visible=0;$ch.PlotArea.Format.Line.Visible=0
 $ax=$ch.Axes(1);$ay=$ch.Axes(2)
 $ax.MinimumScale=$xmin;$ax.MaximumScale=$xmax;$ax.MajorUnit=$xunit;$ax.CrossesAt=$xmin
 $ay.MinimumScale=$ymin;$ay.MaximumScale=$ymax;$ay.MajorUnit=$yunit;$ay.CrossesAt=$ymin
 foreach($a in @($ax,$ay)){
  $a.HasTitle=$false;$a.HasMajorGridlines=$false;$a.TickLabels.Font.Name='Times New Roman';$a.TickLabels.Font.Size=24;$a.TickLabels.Font.Color=RGB '17364C';$a.Format.Line.ForeColor.RGB=RGB '7D8F9C';$a.Format.Line.Weight=1.3;$a.MajorTickMark=3
 }
 $ax.TickLabels.NumberFormat=$xfmt;$ay.TickLabels.NumberFormat=$yfmt
}

$null=Text 'Title' 'Spatial preload reshapes fatigue competition' 38 22 1340 58 43 '17364C' $true
$null=Text 'Subject' 'Bolted-welded lattice wind turbine tower joint' 40 84 1340 40 28 '586F7D'
$tower=NativeSize 'tower_geometry' 35 222 128
$joint=NativeSize 'joint_geometry' 150 185 265
$null=Line 'tower_joint_link' 143 520 175 463 '9AA9B2' 2 $false $true
$null=Text 'structural_context' 'Coupled load transfer' 40 135 420 42 32 '17364C' $true
$null=Line 'side_leader' 238 328 386 275 '617889' 2
$null=Text 'side_label' "Side`nbolts" 391 248 85 68 25 '617889'
$null=Line 'main_leader' 290 384 386 390 '0063B8' 2.6
$null=Text 'main_label' "Main`nbolts" 391 367 85 68 25 '0063B8'
$null=Line 'weld_leader' 251 454 386 522 '008776' 2.6
$null=Text 'weld_label' "Weld`ntoes" 391 501 85 68 25 '008776'
$null=Text 'competition_label' 'Competing damage envelopes' 43 635 425 40 29 '17364C' $true
$eq=$s.Shapes.Item('competition_equation');$eq.LockAspectRatio=-1;$eq.Width=392;$eq.Left=45;$eq.Top=685
$eq.TextFrame2.TextRange.Font.Size=32
$null=Text 'damage_identity' 'Main bolts      Side bolts      Welds' 43 782 423 34 24 '586F7D'

$null=Text 'spatial_panel' 'Weak-sector relocation' 520 135 430 42 32 '17364C' $true
Pattern 'preload_45' 608 255 45
Pattern 'preload_225' 857 255 225
$null=Line 'spatial_compare' 702 254 759 254 '17364C' 3.2 $true
$null=Text 'nominal_match' 'Same nominal mean and histogram' 505 343 460 38 27 '586F7D' $false 2
$null=Shape 'weak_key' 9 521 391 11 11 'E69F00'
$null=Text 'weak_key_text' '279.3 kN' 539 382 140 32 24
$null=Shape 'full_key' 9 741 391 11 11 '617889'
$null=Text 'full_key_text' '651.7 kN' 759 382 140 32 24
$null=Text 'scatter_y_label' 'Joint damage change (%)' 510 432 450 34 26
$chartShape=$s.Shapes.Item('spatial_comparison_chart');$chartShape.Left=497;$chartShape.Top=468;$chartShape.Width=470;$chartShape.Height=264
$ch=$chartShape.Chart
ChartBase $ch .6 .95 .1 -25 100 25 '0.0' '0'
$settings=@(@('0063B8',8),@('617889',1),@('D55E00',3))
for($i=1;$i -le 3;$i++){
 $ser=$ch.SeriesCollection($i);$ser.ChartType=-4169;$ser.Format.Line.Visible=0;$ser.MarkerStyle=[int]$settings[$i-1][1];$ser.MarkerSize=12;$ser.MarkerForegroundColor=RGB $settings[$i-1][0];$ser.MarkerBackgroundColor=16777215
}
$base=$ch.SeriesCollection(4);$base.ChartType=74;$base.MarkerStyle=-4142;$base.Format.Line.Visible=-1;$base.Format.Line.ForeColor.RGB=RGB '9AA9B2';$base.Format.Line.Weight=1.2;$base.Format.Line.DashStyle=4
$shade=Shape 'lower_joint_damage_region' 1 559 644.4 383 39.6 'EDF5FA';$shade.ZOrder(1)
$null=Text 'scatter_x_label' 'Competition-index change' 556 725 410 36 26 '17364C' $false 2
$null=Shape 'ec3_marker' 9 536 772 10 10 'FFFFFF' '0063B8' 2
$null=Text 'ec3_legend' 'EC3' 554 760 75 32 24
$null=Shape 'f1_marker' 1 676 772 10 10 'FFFFFF' '617889' 2
$null=Text 'f1_legend' 'F1' 694 760 65 32 24
$null=Shape 'w3_marker' 7 796 769 14 13 'FFFFFF' 'D55E00' 2
$null=Text 'w3_legend' 'W3' 819 760 70 32 24
$null=Text 'spatial_result' "12/12 pairs shift boltward`n8/12 lower joint damage" 515 796 460 68 28 '0063B8' $true 2
$null=Text 'spatial_basis' 'Matched finite-block assessments' 515 868 460 29 22 '586F7D' $false 2

$null=Text 'exposure_panel' 'Accumulate, then select' 1007 135 410 42 32 '17364C' $true
$null=Text 'point_identity' 'Retain material-point identity' 1007 181 410 36 27 '586F7D'
$null=Text 'exposure_y_label' 'Damage per normalized exposure' 1008 242 405 34 24
$scaleEq=$s.Shapes.Item('damage_scale_equation');$scaleEq.LockAspectRatio=0;$scaleEq.Left=1008;$scaleEq.Top=278;$scaleEq.Width=110;$scaleEq.Height=36;$scaleEq.TextFrame2.TextRange.Font.Size=25
$eShape=$s.Shapes.Item('exposure_chart');$eShape.Left=999;$eShape.Top=320;$eShape.Width=405;$eShape.Height=280
$ech=$eShape.Chart
ChartBase $ech .9999 1.0 .0001 0 1.8 .6 '0.0000' '0.0'
for($i=1;$i -le 4;$i++){
 $ser=$ech.SeriesCollection($i);$ser.ChartType=74;$ser.MarkerStyle=-4142;$ser.Format.Line.Visible=-1
 $ser.Format.Line.ForeColor.RGB=RGB $(if($i -le 2){'B3BEC7'}elseif($i -eq 3){'0063B8'}else{'D55E00'})
 $ser.Format.Line.Weight=$(if($i -le 2){1.5}else{3.4})
 $ser.Format.Line.DashStyle=$(if($i -le 2){4}elseif($i -eq 4){2}else{1})
}
$plot=Import-Csv (Join-Path $src 'exposure_plot.csv');$poly=@()
foreach($r in $plot){$poly+=,@((1055+305*([double]$r.exposure_mix-.9999)/.0001),(552-214*[double]$r.endpoint_shortcut_x1e12/1.8))}
for($i=$plot.Count-1;$i -ge 0;$i--){$r=$plot[$i];$poly+=,@((1055+305*([double]$r.exposure_mix-.9999)/.0001),(552-214*[double]$r.fixed_point_envelope_x1e12/1.8))}
$null=Polygon 'shortcut_overestimate_region' $poly 'FBEADD'
$crossX=1055+305*([double]$plot[1].exposure_mix-.9999)/.0001
$crossY=552-214*[double]$plot[1].fixed_point_envelope_x1e12/1.8
$null=Shape 'actual_material_point_switch' 9 ($crossX-4) ($crossY-4) 8 8 '0063B8'
$null=Text 'exposure_x_label' 'Source-count mixture fraction' 1010 599 400 36 25 '17364C' $false 2
$null=Line 'point_legend_line' 1022 650 1067 650 'B3BEC7' 1.5 $false $true
$null=Text 'point_legend' 'Material-point lines' 1080 634 323 33 24
$null=Line 'true_legend_line' 1022 686 1067 686 '0063B8' 3.4
$null=Text 'true_legend' 'Fixed-point envelope' 1080 670 323 33 24
$null=Line 'shortcut_legend_line' 1022 722 1067 722 'D55E00' 3.4 $false $true
$null=Text 'shortcut_legend' 'Endpoint-maxima shortcut' 1080 706 323 33 24
$null=Text 'overestimate_value' '+49.7400%' 1012 750 390 57 43 'D55E00' $true 2
$null=Text 'overestimate_label' 'Maximum overestimate' 1012 803 390 34 26 'D55E00' $false 2
$null=Text 'exposure_condition' "Main bolts, 30% nominal preload`nDescending branch, W3 resistance" 1009 832 404 58 23 '586F7D' $false 2

$notes=@'
Sources
Structural geometry and the editable competition equation were extracted from the final manuscript Figure 1 and the previously delivered editable Graphical Abstract. Geometry is an explanatory drawing, not a newly simulated deformation field.
The two preload layouts use the actual 24 main-bolt angular locations in sources/preload_positions.csv. Each has six nominal commands of 279.3 kN and eighteen of 651.7 kN. The same nominal mean is 558.6 kN. The layouts compare equilibrated states, not a chronological relaxation history.
The spatial scatter reproduces Figure 8(c) from sources/spatial_comparison.csv. Horizontal coordinates are C225 minus C45. Vertical coordinates are 100 times (Dnode225/Dnode45 minus 1). Twelve assessment pairs combine three resistance choices and four weld-stress definitions. They are not twelve independent specimens. All twelve shifts are boltward, eight reduce joint damage.
C is the logarithm of the larger main-bolt or side-bolt damage divided by weld damage. Subscripts m, s and w denote the three populations.
The exposure detail reproduces Figure 13(a). Sources are sources/exposure_segments.csv and sources/exposure_summary.csv. The condition is main bolts, nominal preload ratio 0.30, descending branch, W3 resistance. Point A is main_03, element 30, integration point 1, section angle -177.5 degrees. Point B is main_16, element 160, integration point 1, section angle -2.5 degrees.
Exposure mix zero gives equal-bin weights and one gives source-count weights over 1516 populated bins. Each material-point line is (1-lambda) times its normalized_equal value plus lambda times its normalized_source value. The plotted window is 0.9999 to 1. The switch is at 0.9999481909037348. The blue line is the maximum after material-point accumulation. The orange line interpolates independently selected endpoint maxima. Its maximum relative overestimate is 49.739992677360456 percent. The gray dashed lines are the two material-point contributions.
Data are in the native embedded chart workbooks and accompanying CSV files. There are no raster photographs or generated simulation images in this graphical abstract.
The final manuscript and Supplementary Information provide the scientific conditions and definitions. Journal guidance is Engineering Structures, Guide for Authors, official saved copy of 29 October 2026, graphical abstract section. The Elsevier general graphical abstract guidance was accessed on 2 December 2026 at https://www.elsevier.com/en-au/researcher/author/tools-and-resources/graphical-abstract . Canvas proportions follow the requested unrestricted design.
'@
$s.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text=$notes.Replace("`n","`r")
foreach($key in @('Title','Subject','Author','Keywords','Comments','Last Author')){try{$p.BuiltInDocumentProperties.Item($key).Value=''}catch{}}
$pptx=Join-Path $out 'graphical_abstract_final.pptx';$pdf=Join-Path $out 'graphical_abstract_final.pdf'
$p.SaveAs($pptx,24);$p.SaveAs($pdf,32)
$p.Close()
Write-Output 'Editable figure saved and exported'
