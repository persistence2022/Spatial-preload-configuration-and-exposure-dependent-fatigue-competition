param([Parameter(Mandatory=$true)][string]$PackageRoot,[Parameter(Mandatory=$true)][string]$WorkDirectory,[Parameter(Mandatory=$true)][string]$OutputDirectory)
$ErrorActionPreference='Stop'
$dataPath=Join-Path $PackageRoot 'Data and Code/Graphical_Abstract/spatial_comparison.csv'
$source=Join-Path $PackageRoot 'Data and Code/Research_Assets/04_方法与机制图/Figure01_Method.pptx'
$rows=Import-Csv -LiteralPath $dataPath
if($rows.Count -ne 12){throw 'Expected 12 matched assessment views'}
$sourceHash=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class GraphicalAbstractPowerPoint {
 [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app);
 public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;}
}
'@
try{$app=[GraphicalAbstractPowerPoint]::Get()}catch{
 Start-Process -FilePath (Join-Path $env:ProgramFiles 'Microsoft Office\root\Office16\POWERPNT.EXE') -ArgumentList '/automation' -WindowStyle Hidden
 for($i=0;$i -lt 30;$i++){Start-Sleep -Milliseconds 500;try{$app=[GraphicalAbstractPowerPoint]::Get();break}catch{}}
}
if($app.Name -ne 'Microsoft PowerPoint'){throw 'Actual Microsoft PowerPoint required'}
$before=$app.Presentations.Count
$seed=Join-Path $WorkDirectory 'Graphical_Abstract_native_seed.pptx'
$p=$app.Presentations.Open($seed,0,0,0)
$p.PageSetup.SlideWidth=1440;$p.PageSetup.SlideHeight=576
$s=$p.Slides.Item(1);$s.FollowMasterBackground=0;$s.Background.Fill.ForeColor.RGB=16777215
function RGB([string]$h){[Convert]::ToInt32($h.Substring(0,2),16)+256*[Convert]::ToInt32($h.Substring(2,2),16)+65536*[Convert]::ToInt32($h.Substring(4,2),16)}
function Text([string]$name,[string]$label,[single]$x,[single]$y,[single]$w,[single]$h,[single]$size,[string]$color='17364C',[bool]$bold=$false,[int]$align=1){
 $sh=$s.Shapes.AddTextbox(1,$x,$y,$w,$h);$sh.Name=$name
 $tf=$sh.TextFrame;$tf.MarginLeft=0;$tf.MarginRight=0;$tf.MarginTop=0;$tf.MarginBottom=0;$tf.AutoSize=0;$tf.WordWrap=0
 $tr=$tf.TextRange;$tr.Text=$label.Replace("`n","`r");$tr.Font.Name='Times New Roman';$tr.Font.Size=$size;$tr.Font.Color.RGB=RGB $color;$tr.Font.Bold=$(if($bold){-1}else{0})
 $tr.Font.NameAscii='Times New Roman';$tr.Font.NameFarEast='Times New Roman';$tr.Font.NameComplexScript='Times New Roman'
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
function CopyNative([string]$old,[string]$name,[single]$x,[single]$y,[single]$scale){
 $sh=$s.Shapes.Item($old);$sh.Name=$name
 $sh.LockAspectRatio=-1;$sh.Width=$sh.Width*$scale;$sh.Left=$x;$sh.Top=$y
 if($sh.Type -eq 17){$sh.TextFrame.TextRange.Font.Size=24;$sh.TextFrame2.TextRange.Font.Size=24;$sh.LockAspectRatio=0;$sh.Height=95}
 return $sh
}
function Sector([string]$name,[double]$cx,[double]$cy,[double]$radius,[double]$center,[string]$color){
 $ring=Shape ($name+'_ring') 9 ($cx-$radius) ($cy-$radius) (2*$radius) (2*$radius) 'EDF1F4' '667580' 2
 $ff=$s.Shapes.BuildFreeform(0,[single]$cx,[single]$cy)
 for($k=0;$k -le 18;$k++){$a=($center-45+5*$k)*[math]::PI/180;$ff.AddNodes(0,0,[single]($cx+$radius*[math]::Cos($a)),[single]($cy-$radius*[math]::Sin($a)))}
 $ff.AddNodes(0,0,[single]$cx,[single]$cy);$sh=$ff.ConvertToShape();$sh.Name=$name+'_weak_sector';$sh.Fill.Solid();$sh.Fill.ForeColor.RGB=RGB $color;$sh.Line.Visible=0
 $null=Shape ($name+'_hub') 9 ($cx-19) ($cy-19) 38 38 'FFFFFF' '667580' 1.3
}

                                                                                        
$null=Text 'spatial_heading' 'Spatial preload placement' 28 22 410 44 34 '17364C' $true
$null=Text 'joint_identity' 'Bolted-welded lattice tower joint' 28 66 414 32 25
$null=CopyNative 'actual_tower' 'tower_geometry' 30 120 1.33
$null=CopyNative 'actual_KK_joint' 'joint_geometry' 139 112 1.65
$null=Line 'tower_to_joint' 85 262 131 220 '82919C' 1.6 $false $true
$null=Line 'main_bolt_pointer' 225 234 319 210 '0063B8' 2
$null=Text 'main_bolt_label' 'Main bolts' 322 191 125 34 27 '0063B8'
$null=Line 'side_bolt_pointer' 193 200 319 139 '667580' 1.8
$null=Text 'side_bolt_label' 'Side bolts' 322 121 125 34 27 '667580'
$null=Line 'weld_pointer' 201 277 319 303 '008776' 2
$null=Text 'weld_label' 'Weld toes' 322 288 125 34 27 '008776'
Sector 'sector_45' 150 409 43 45 '0063B8'
Sector 'sector_225' 320 409 43 225 '8A57A2'
$null=Text 'sector45_label' '45°' 126 457 60 32 28 '0063B8' $true 2
$null=Text 'sector225_label' '225°' 287 457 70 32 28 '8A57A2' $true 2
$null=Line 'relocation_arrow' 209 407 258 407 '17364C' 2.5 $true
$null=Text 'same_nominal' "Same nominal mean`nand command histogram" 70 499 360 70 28 '17364C' $false 2

$null=Line 'mechanics_to_comparison' 450 266 487 266 '17364C' 3 $true
$null=Text 'comparison_heading' 'Control and severity separate' 492 22 540 44 34 '17364C' $true
$null=Text 'comparison_basis' '12 matched finite-block assessment views' 500 66 540 33 25
$null=CopyNative 'competition' 'competition_equation' 500 99 2.55
$null=CopyNative 'severity' 'severity_equation' 842 108 2.25

$chsh=$s.Shapes.Item('spatial_comparison_chart');$chsh.Left=493;$chsh.Top=184;$chsh.Width=531;$chsh.Height=304;$ch=$chsh.Chart
$ch.HasTitle=$false;$ch.HasLegend=$true;$ch.Legend.Position=-4107;$ch.Legend.Font.Name='Times New Roman';$ch.Legend.Font.Size=22
$ch.ChartArea.Format.Line.Visible=0;$ch.ChartArea.Format.Fill.Visible=0;$ch.PlotArea.Format.Fill.Visible=0;$ch.PlotArea.Format.Line.Visible=0
$settings=@(@('EC3','0063B8',8,2),@('F1','667580',1,6),@('W3','D55E00',3,10))
$seriesIndex=0
foreach($v in $settings){
 $seriesIndex++;$ser=$ch.SeriesCollection($seriesIndex);$ser.Name=$v[0]
 $ser.MarkerStyle=[int]$v[2];$ser.MarkerSize=10;$ser.MarkerForegroundColor=RGB $v[1];$ser.MarkerBackgroundColor=16777215;$ser.Format.Line.Visible=0
}
$base=$ch.SeriesCollection(4);$base.ChartType=74;$base.MarkerStyle=-4142;$base.Format.Line.ForeColor.RGB=RGB '82919C';$base.Format.Line.Weight=1.3;$base.Format.Line.DashStyle=4
try{$ch.Legend.LegendEntries(4).Delete()}catch{}
$ax=$ch.Axes(1);$ay=$ch.Axes(2)
$ax.MinimumScale=0.6;$ax.MaximumScale=0.95;$ax.MajorUnit=0.1;$ax.CrossesAt=0.6
$ay.MinimumScale=0.5;$ay.MaximumScale=2.0;$ay.MajorUnit=0.5;$ay.CrossesAt=0.5
foreach($a in @($ax,$ay)){$a.TickLabels.Font.Name='Times New Roman';$a.TickLabels.Font.Size=22;$a.TickLabels.Font.Color=RGB '17364C';$a.Format.Line.ForeColor.RGB=RGB '667580';$a.Format.Line.Weight=1.2;$a.HasTitle=$false;$a.HasMajorGridlines=$false}
$ax.TickLabels.NumberFormat='0.0';$ay.TickLabels.NumberFormat='0.0'
                                                                               
$null=Text 'ratio_axis_label' 'Joint damage ratio (225°/45°)' 500 167 500 31 25
$null=Text 'comparison_axis_label' 'Competition-index change' 610 477 400 33 26 '17364C' $false 2
$null=Text 'comparison_summary' "12/12 towards bolt control`n8/12 lower joint damage" 510 512 510 62 25 '0063B8' $true 2

                                                                              
$null=Text 'exposure_heading' 'Exposure and hotspots' 1050 22 365 80 33 '17364C' $true
$null=Text 'exposure_method' 'Accumulate at material points' 1052 111 370 62 27
$exposureMath=CopyNative 'point_damage' 'exposure_envelope_equation' 1052 168 1.9
$exposureMath.Width=375
$null=Text 'point_switch_count' '19' 1060 257 110 90 74 '0063B8' $true
$null=Text 'point_switch_label' "hotspot switches`n16/48 population`nfamilies" 1170 267 248 95 25
$null=Text 'population_switch_count' '0' 1060 374 110 90 74 '008776' $true
$null=Text 'population_switch_label' "population switches`n36 joint-level families" 1170 384 248 75 25
$null=Text 'exposure_condition' 'Source-count to equal-bin weights' 1056 469 365 34 24
$null=Text 'engineering_meaning' "Location-specific inspection`nTrack control and severity" 1050 510 375 64 25 '17364C' $true

                                                                          
$s.Shapes.Range([object[]]@('sector_45_ring','sector_45_weak_sector','sector_45_hub','sector45_label')).Group().Name='preload_pattern_45'
$s.Shapes.Range([object[]]@('sector_225_ring','sector_225_weak_sector','sector_225_hub','sector225_label')).Group().Name='preload_pattern_225'
foreach($key in @('Title','Subject','Author','Keywords','Comments','Last Author')){try{$p.BuiltInDocumentProperties.Item($key).Value=''}catch{}}
$pptx=Join-Path $OutputDirectory 'Graphical_Abstract.pptx';$pdf=Join-Path $OutputDirectory 'Graphical_Abstract.pdf'
$p.SaveAs($pptx,24);$p.SaveAs($pdf,32)
$png=Join-Path $WorkDirectory 'Graphical_Abstract_native.png';$s.Export($png,'PNG',3000,1200)
$s.Export((Join-Path $WorkDirectory 'Graphical_Abstract_200px.png'),'PNG',500,200)
$s.Export((Join-Path $WorkDirectory 'Graphical_Abstract_6000px.png'),'PNG',6000,2400)
$objects=@()
foreach($sh in $s.Shapes){
 $o=[ordered]@{name=$sh.Name;type=[int]$sh.Type;connector=[int]$sh.Connector;left=$sh.Left;top=$sh.Top;width=$sh.Width;height=$sh.Height}
 if($sh.HasTextFrame -eq -1 -and $sh.TextFrame.HasText -eq -1){$o.text=$sh.TextFrame.TextRange.Text;$o.bound_width=$sh.TextFrame.TextRange.BoundWidth;$o.bound_height=$sh.TextFrame.TextRange.BoundHeight;$o.font=$sh.TextFrame.TextRange.Font.Name}
 $objects+=@($o)
}
$record=[ordered]@{application=$app.Name;version=$app.Version;operation='Native Microsoft PowerPoint shape construction, imported native-group and equation layout editing, native editable chart styling with embedded workbook, save and export';source=$source;source_sha256=$sourceHash;data=$dataPath;data_sha256=(Get-FileHash $dataPath).Hash;canvas_points=@(1440,576);presentations_before=$before;objects=$objects;chart_series_count=$ch.SeriesCollection().Count;pptx=$pptx;pdf=$pdf;completed_at=(Get-Date -Format o)}
$p.Close()
if((Get-FileHash $source).Hash -ne $sourceHash){throw 'Source changed'}
$record|ConvertTo-Json -Depth 10|Set-Content -LiteralPath (Join-Path $WorkDirectory 'Graphical_Abstract_actual_PowerPoint_execution.json') -Encoding utf8
Write-Output ('Created native Graphical Abstract in '+$app.Name+' '+$app.Version)