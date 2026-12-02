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
public static class FigureThreeApp { [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app); public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;} }
'@
function GetPPT {
 try{$a=[FigureThreeApp]::Get();$null=$a.Presentations.Count;return $a}catch{
  Start-Process -FilePath $PowerPointPath -ArgumentList '/automation' -WindowStyle Hidden
  for($k=0;$k -lt 30;$k++){Start-Sleep -Milliseconds 500;try{$a=[FigureThreeApp]::Get();$null=$a.Presentations.Count;return $a}catch{}}
 };throw 'PowerPoint unavailable'
}
$app=GetPPT
foreach($opened in @($app.Presentations)){if($opened.FullName -eq (Join-Path $src 'native_seed.pptx')){$opened.Saved=-1;$opened.Close()}}
$app=GetPPT
$p=$null
for($retry=0;$retry -lt 4 -and $null -eq $p;$retry++){try{$p=$app.Presentations.Open((Join-Path $src 'native_seed.pptx'),0,0,0)}catch{Start-Sleep -Milliseconds 800;$app=GetPPT}}
if($null -eq $p){throw 'PowerPoint could not open the figure seed'}
$layout=Get-Content -LiteralPath (Join-Path $src 'figure3_layout.json') -Raw -Encoding utf8|ConvertFrom-Json
$p.PageSetup.SlideWidth=[single]$layout.width;$p.PageSetup.SlideHeight=[single]$layout.height
$s=$p.Slides.Item(1);$s.FollowMasterBackground=0;$s.Background.Fill.Solid();$s.Background.Fill.ForeColor.RGB=16777215
$s.Shapes.Item($layout.unused_equation).Delete()
function RGB([string]$h){[Convert]::ToInt32($h.Substring(0,2),16)+256*[Convert]::ToInt32($h.Substring(2,2),16)+65536*[Convert]::ToInt32($h.Substring(4,2),16)}
foreach($o in $layout.objects){
 if($o.kind -eq 'native'){
  $sh=$s.Shapes.Item($o.name);$sh.LockAspectRatio=0;$sh.Left=[single]$o.x;$sh.Top=[single]$o.y;$sh.Width=[single]$o.w;$sh.Height=[single]$o.h;$sh.TextFrame2.TextRange.Font.Size=[single]$o.size;$sh.TextFrame2.AutoSize=0
 }elseif($o.kind -eq 'text'){
  $sh=$s.Shapes.AddTextbox(1,[single]$o.x,[single]$o.y,[single]$o.w,[single]$o.h)
  $tf=$sh.TextFrame;$tf.MarginLeft=0;$tf.MarginRight=0;$tf.MarginTop=0;$tf.MarginBottom=0;$tf.AutoSize=0;$tf.WordWrap=0
  $tr=$tf.TextRange;$tr.Text=$o.text.Replace("`n","`r");$tr.Font.Name='Times New Roman';$tr.Font.NameAscii='Times New Roman';$tr.Font.NameFarEast='Times New Roman';$tr.Font.NameComplexScript='Times New Roman';$tr.Font.Size=[single]$o.size;$tr.Font.Bold=$(if($o.bold){-1}else{0});$tr.Font.Color.RGB=RGB $o.color
  $tr.ParagraphFormat.Alignment=[int]$o.align;$tr.ParagraphFormat.SpaceBefore=0;$tr.ParagraphFormat.SpaceAfter=0
  $sh.TextFrame2.AutoSize=0;$sh.Width=[single]$o.w;$sh.Height=[single]$o.h
 }elseif($o.kind -eq 'line'){
  $sh=$s.Shapes.AddConnector(1,[single]$o.x,[single]$o.y,[single]$o.x2,[single]$o.y2);$sh.Line.ForeColor.RGB=RGB $o.color;$sh.Line.Weight=[single]$o.width
  if($o.arrow){$sh.Line.EndArrowheadStyle=3};if($o.dash){$sh.Line.DashStyle=4}
 }elseif($o.kind -eq 'shape'){
  $sh=$s.Shapes.AddShape([int]$o.type,[single]$o.x,[single]$o.y,[single]$o.w,[single]$o.h);$sh.Fill.Solid();$sh.Fill.ForeColor.RGB=RGB $o.fill
  if($o.width -eq 0){$sh.Line.Visible=0}else{$sh.Line.ForeColor.RGB=RGB $o.stroke;$sh.Line.Weight=[single]$o.width}
 }elseif($o.kind -eq 'polyline'){
  $pts=$o.points;$f=$s.Shapes.BuildFreeform(0,[single]$pts[0][0],[single]$pts[0][1])
  for($j=1;$j -lt $pts.Count;$j++){$f.AddNodes(0,0,[single]$pts[$j][0],[single]$pts[$j][1])}
  $sh=$f.ConvertToShape();$sh.Fill.Visible=0;$sh.Line.ForeColor.RGB=RGB $o.color;$sh.Line.Weight=[single]$o.width
 };$sh.Name=$o.name
}
function ChartStyle($ch){
 $ch.HasTitle=$false;$ch.HasLegend=$false
 $ch.ChartArea.Format.Fill.Visible=0;$ch.ChartArea.Format.Line.Visible=0;$ch.PlotArea.Format.Fill.Visible=0;$ch.PlotArea.Format.Line.Visible=0
 foreach($a in @($ch.Axes(1),$ch.Axes(2))){$a.HasTitle=$false;$a.HasMajorGridlines=$false;$a.TickLabels.Font.Name='Times New Roman';$a.TickLabels.Font.Size=26;$a.TickLabels.Font.Color=RGB '17364C';$a.Format.Line.ForeColor.RGB=RGB '8B9EAA';$a.Format.Line.Weight=1.5;$a.MajorTickMark=3}
}
$cs=$s.Shapes.Item('population_chart');$cs.Left=60;$cs.Top=725;$cs.Width=660;$cs.Height=222
$ch=$cs.Chart;$ch.ChartType=57;ChartStyle $ch
$ch.Axes(1).ReversePlotOrder=$true;$ch.Axes(1).Crosses=2
$ch.Axes(2).MinimumScale=0;$ch.Axes(2).MaximumScale=20;$ch.Axes(2).MajorUnit=5;$ch.Axes(2).TickLabels.NumberFormat='0'
$ch.ChartGroups(1).GapWidth=70;$ch.ChartGroups(1).Overlap=0
$colors=@('0063B8','617889','008776')
for($i=1;$i -le 2;$i++){
 $ser=$ch.SeriesCollection($i);$ser.Format.Line.Visible=0
 for($j=1;$j -le 3;$j++){$pt=$ser.Points($j);$pt.Format.Fill.Solid();$pt.Format.Fill.ForeColor.RGB=RGB $colors[$j-1];$pt.Format.Fill.Transparency=[double]$(if($i -eq 1){0.65}else{0.0});$pt.Format.Line.Visible=0}
 $ser.ApplyDataLabels();$ser.DataLabels().ShowValue=$true;$ser.DataLabels().NumberFormat='0.0000';$ser.DataLabels().Position=2;$ser.DataLabels().Font.Name='Times New Roman';$ser.DataLabels().Font.Size=23;$ser.DataLabels().Font.Color=RGB '17364C'
}

$ds=$s.Shapes.Item('decision_chart');$ds.Left=850;$ds.Top=728;$ds.Width=610;$ds.Height=242
$dc=$ds.Chart;ChartStyle $dc
$ax=$dc.Axes(1);$ay=$dc.Axes(2)
$ax.MinimumScale=-1.6;$ax.MaximumScale=0;$ax.MajorUnit=0.4;$ax.CrossesAt=-1.6;$ax.TickLabels.NumberFormat='0.0'
$ay.MinimumScale=12;$ay.MaximumScale=17;$ay.MajorUnit=1;$ay.CrossesAt=12;$ay.TickLabels.NumberFormat='0'
for($i=1;$i -le 2;$i++){
 $ser=$dc.SeriesCollection($i);$ser.ChartType=-4169;$ser.Format.Line.Visible=0;$ser.MarkerSize=13;$ser.MarkerStyle=$(if($i -eq 1){8}else{1});$ser.MarkerForegroundColor=RGB '0063B8';$ser.MarkerBackgroundColor=$(if($i -eq 1){16777215}else{(RGB '0063B8')})
}
$ss=$dc.SeriesCollection(3);$ss.ChartType=74;$ss.MarkerStyle=-4142;$ss.Format.Line.Visible=-1;$ss.Format.Line.ForeColor.RGB=RGB '0063B8';$ss.Format.Line.Weight=2.8
$vals=Import-Csv (Join-Path $src 'spatial_population_example.csv')
$xa=[double]$vals[0].C_recomputed;$xb=[double]$vals[1].C_recomputed;$ya=[double]$vals[0].D_n_x1e6;$yb=[double]$vals[1].D_n_x1e6
$px1=$ds.Left+$dc.PlotArea.InsideLeft+($xa+1.6)/1.6*$dc.PlotArea.InsideWidth;$py1=$ds.Top+$dc.PlotArea.InsideTop+(17-$ya)/5*$dc.PlotArea.InsideHeight
$px2=$ds.Left+$dc.PlotArea.InsideLeft+($xb+1.6)/1.6*$dc.PlotArea.InsideWidth;$py2=$ds.Top+$dc.PlotArea.InsideTop+(17-$yb)/5*$dc.PlotArea.InsideHeight
$arrow=$s.Shapes.AddConnector(1,[single]($px1+0.12*($px2-$px1)),[single]($py1+0.12*($py2-$py1)),[single]($px2-0.09*($px2-$px1)),[single]($py2-0.09*($py2-$py1)))
$arrow.Name='layout_comparison_arrow';$arrow.Line.ForeColor.RGB=RGB '0063B8';$arrow.Line.Weight=2.8;$arrow.Line.EndArrowheadStyle=3
$s.Shapes.Item('condition_arrow').Left=$px1-75;$s.Shapes.Item('condition_arrow').Top=$py1-46
$s.Shapes.Item('condition_arrow2').Left=$px2+12;$s.Shapes.Item('condition_arrow2').Top=$py2-15
foreach($prefix in @('fiber_A','fiber_B')){$names=@();foreach($sh in $s.Shapes){if($sh.Name.StartsWith($prefix+'_')){$names+=@($sh.Name)}};$s.Shapes.Range($names).Group().Name=$prefix}
$s.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text=$layout.notes.Replace("`n","`r")
foreach($key in @('Title','Subject','Author','Keywords','Comments','Last Author')){try{$p.BuiltInDocumentProperties.Item($key).Value=''}catch{}}
$p.SaveAs((Join-Path $out 'Figure_3_Fatigue_Framework.pptx'),24)
$p.SaveAs((Join-Path $out 'Figure_3_Fatigue_Framework.pdf'),32)
$s.Export((Join-Path $out 'Figure_3_Fatigue_Framework.emf'),'EMF')
$s.Export((Join-Path $out 'Figure_3_Fatigue_Framework_preview.png'),'PNG',1800,1273)
$p.Close()
Write-Output 'Editable figure saved and exported'
