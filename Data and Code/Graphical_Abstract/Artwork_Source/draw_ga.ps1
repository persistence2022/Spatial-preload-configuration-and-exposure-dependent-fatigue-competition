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

$null=Text 'Title' 'Spatial preload patterns can shift fatigue control from welds to bolts' 38 22 1340 58 43 '17364C' $true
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
$null=Text 'spatial_result' "Bolt-to-weld damage ratio rose in 12/12`nControl shifted to main bolts in 4/12" 486 792 492 74 27 '0063B8' $true 2
$null=Text 'spatial_basis' 'Peak joint damage fell in 8/12' 490 860 475 34 24 '586F7D' $false 2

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
The tower and KK joint geometry and the competition equation are native objects from source_native.pptx. The bolt positions and nominal forces are listed in preload_positions.csv. Both equilibrated layouts have a nominal mean of 558.6 kN.
The central plot uses spatial_comparison.csv. The horizontal axis gives the competition index at 225° minus that at 45°. The vertical axis gives the percentage change in joint damage relative to 45°. The 12 matched comparisons combine three bolt resistance choices with four weld stress definitions.
The competition index is the natural logarithm of the maximum bolt damage divided by weld damage. The subscripts m, s and w denote main bolts, side bolts and welds.
The right plot uses exposure_segments.csv, exposure_plot.csv and exposure_summary.csv. The main-bolt case uses W3 resistance, the descending branch and a nominal preload ratio of 0.30. Equal-bin and source-count weights are mixed over 1516 occupied cells.
The blue line selects the largest accumulated point damage. The dotted line mixes the two endpoint maxima independently. The peak relative overestimate is 49.7400% at a source-count mixture fraction of approximately 0.99994819.
'@
$s.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text=$notes.Replace("`n","`r")
foreach($key in @('Title','Subject','Author','Keywords','Comments','Last Author')){try{$p.BuiltInDocumentProperties.Item($key).Value=''}catch{}}
$pptx=Join-Path $out 'graphical_abstract_final.pptx';$pdf=Join-Path $out 'graphical_abstract_final.pdf'
$p.SaveAs($pptx,24);$p.SaveAs($pdf,32)
$p.Close()
Write-Output 'Editable figure saved and exported'
