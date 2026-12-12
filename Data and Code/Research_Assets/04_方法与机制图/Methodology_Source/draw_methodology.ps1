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
public static class MethodApp {
 [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app);
 public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;}
}
'@
try{$app=[MethodApp]::Get()}catch{
 Start-Process -FilePath $PowerPointPath -ArgumentList '/automation' -WindowStyle Hidden
 for($k=0;$k -lt 30;$k++){Start-Sleep -Milliseconds 500;try{$app=[MethodApp]::Get();break}catch{}}
}
if($app.Name -ne 'Microsoft PowerPoint'){throw 'PowerPoint unavailable'}
$layout=Get-Content -LiteralPath (Join-Path $src 'methodology_layout.json') -Raw -Encoding utf8|ConvertFrom-Json
$p=$app.Presentations.Open((Join-Path $src 'method_native_seed.pptx'),0,0,0)
$p.PageSetup.SlideWidth=[single]$layout.width;$p.PageSetup.SlideHeight=[single]$layout.height
$s=$p.Slides.Item(1);$s.FollowMasterBackground=0;$s.Background.Fill.Solid();$s.Background.Fill.ForeColor.RGB=16777215
function RGB([string]$h){[Convert]::ToInt32($h.Substring(0,2),16)+256*[Convert]::ToInt32($h.Substring(2,2),16)+65536*[Convert]::ToInt32($h.Substring(4,2),16)}
foreach($o in $layout.objects){
 if($o.kind -eq 'native'){
  $sh=$s.Shapes.Item($o.name);$sh.LockAspectRatio=-1;$sh.Width=[single]$o.w;$sh.Left=[single]$o.x;$sh.Top=[single]$o.y
  if($null -ne $o.h){$sh.LockAspectRatio=0;$sh.Height=[single]$o.h;$sh.TextFrame2.TextRange.Font.Size=[single]$o.size;$sh.TextFrame2.AutoSize=0}
 }elseif($o.kind -eq 'text'){
  $sh=$s.Shapes.AddTextbox(1,[single]$o.x,[single]$o.y,[single]$o.w,[single]$o.h)
  $tf=$sh.TextFrame;$tf.MarginLeft=0;$tf.MarginRight=0;$tf.MarginTop=0;$tf.MarginBottom=0;$tf.AutoSize=0;$tf.WordWrap=0
  $tr=$tf.TextRange;$tr.Text=$o.text.Replace("`n","`r");$tr.Font.Name='Times New Roman';$tr.Font.NameAscii='Times New Roman';$tr.Font.NameFarEast='Times New Roman';$tr.Font.NameComplexScript='Times New Roman';$tr.Font.Size=[single]$o.size;$tr.Font.Bold=$(if($o.bold){-1}else{0});$tr.Font.Color.RGB=RGB $o.color
  $tr.ParagraphFormat.Alignment=[int]$o.align;$tr.ParagraphFormat.SpaceBefore=0;$tr.ParagraphFormat.SpaceAfter=0
  $sh.TextFrame2.AutoSize=0;$sh.Width=[single]$o.w;$sh.Height=[single]$o.h
 }elseif($o.kind -eq 'line'){
  $sh=$s.Shapes.AddConnector(1,[single]$o.x,[single]$o.y,[single]$o.x2,[single]$o.y2)
  $sh.Line.ForeColor.RGB=RGB $o.color;$sh.Line.Weight=[single]$o.width
  if($o.arrow){$sh.Line.EndArrowheadStyle=3};if($o.dash){$sh.Line.DashStyle=4};if($o.name -eq 'spatial_arrow'){$sh.Line.BeginArrowheadStyle=3}
 }elseif($o.kind -eq 'shape'){
  $sh=$s.Shapes.AddShape([int]$o.type,[single]$o.x,[single]$o.y,[single]$o.w,[single]$o.h)
  $sh.Fill.Solid();$sh.Fill.ForeColor.RGB=RGB $o.fill
  if($o.width -eq 0){$sh.Line.Visible=0}else{$sh.Line.ForeColor.RGB=RGB $o.stroke;$sh.Line.Weight=[single]$o.width}
 }elseif($o.kind -eq 'polyline'){
  $pts=$o.points;$f=$s.Shapes.BuildFreeform(0,[single]$pts[0][0],[single]$pts[0][1])
  for($j=1;$j -lt $pts.Count;$j++){$f.AddNodes(0,0,[single]$pts[$j][0],[single]$pts[$j][1])}
  $sh=$f.ConvertToShape();$sh.Fill.Visible=0;$sh.Line.ForeColor.RGB=RGB $o.color;$sh.Line.Weight=[single]$o.width
  if($o.dash){$sh.Line.DashStyle=4};if($o.name -eq 'spatial_arrow'){$sh.Line.BeginArrowheadStyle=3}
 }
 $sh.Name=$o.name
}
foreach($prefix in @('layout45','layout225')){
 $names=@();foreach($sh in $s.Shapes){if($sh.Name.StartsWith($prefix+'_')){$names+=@($sh.Name)}}
 if($names.Count -gt 0){$s.Shapes.Range($names).Group().Name=$prefix}
}
$sets=@{
 plate_contact=@('plate_top','plate_bottom','bolt_shaft581','bolt_shaft702','bolt_nut581','bolt_nut702','bolt_head581','bolt_head702','normal615','normal635','normal655','normal675')
 fixed_bolt_fiber=@('fixed_section','fiber_radius','fiber_point')
 fixed_weld_toe=@('weld_section','toe_point','normal_dir')
 load_path=@('finite_path','finite_axis','finite_peak1','finite_peak2','finite_min')
 cell_domain=@('cell_v0','cell_v1','cell_v2','cell_v3','cell_v4','cell_v5','cell_v6','cell_h0','cell_h1','cell_h2','cell_h3')
}
foreach($g in $sets.Keys){$s.Shapes.Range($sets[$g]).Group().Name=$g}
$s.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text=$layout.notes.Replace("`n","`r")
foreach($key in @('Title','Subject','Author','Keywords','Comments','Last Author')){try{$p.BuiltInDocumentProperties.Item($key).Value=''}catch{}}
$path=Join-Path $out 'Figure_1_Methodology.pptx'
$p.SaveAs($path,24);$p.SaveAs((Join-Path $out 'Figure_1_Methodology.pdf'),32)
$s.Export((Join-Path $out 'Figure_1_Methodology.emf'),'EMF')
$s.Export((Join-Path $out 'Figure_1_Methodology_preview.png'),'PNG',1600,1230)
$p.Close()
Write-Output 'Editable figure saved and exported'
