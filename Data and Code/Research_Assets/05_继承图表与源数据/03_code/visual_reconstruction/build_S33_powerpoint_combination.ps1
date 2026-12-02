param([string]$Root=(Split-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) -Parent))
$ErrorActionPreference='Stop'
Add-Type -TypeDefinition 'using System;using System.Runtime.InteropServices;public static class S33PowerPoint {[DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app);public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;}}'
try{$app=[S33PowerPoint]::Get()}catch{Start-Process -FilePath (Join-Path ${env:ProgramFiles} 'Microsoft Office\root\Office16\POWERPNT.EXE') -ArgumentList '/automation' -WindowStyle Hidden;for($n=0;$n -lt 30;$n++){Start-Sleep -Milliseconds 500;try{$app=[S33PowerPoint]::Get();break}catch{}}}
if($app.Name -ne 'Microsoft PowerPoint'){throw 'Actual PowerPoint is required'}
$folder=Join-Path $Root '05_继承图表与源数据\07_reconstructed_results\FigS33';$base=Join-Path $folder 'FigS33';$json=Join-Path $folder 'S33_native_diagram_objects.json';$svg=Join-Path $folder 'S33_quantitative_panels.svg';$layout=Get-Content -LiteralPath $json -Raw -Encoding UTF8|ConvertFrom-Json
$w=[single]$layout.width_pt;$h=[single]$layout.height_pt;$apos=@($layout.axes_position);$xlim=@($layout.xlim);$ylim=@($layout.ylim)
function PX([double]$v){return [single](($apos[0]+($v-$xlim[0])/($xlim[1]-$xlim[0])*$apos[2])*$w)}
function PY([double]$v){return [single]((1-($apos[1]+($v-$ylim[0])/($ylim[1]-$ylim[0])*$apos[3]))*$h)}
function RGB($v){return [int]([Math]::Round($v[0]*255)+256*[Math]::Round($v[1]*255)+65536*[Math]::Round($v[2]*255))}
function SetLine($shape,$color,$weight,$style){$shape.Line.ForeColor.RGB=(RGB $color);$shape.Line.Weight=[single]$weight;if($style -eq '--'){$shape.Line.DashStyle=4}else{$shape.Line.DashStyle=1}}
$app.DisplayAlerts=1;for($ii=$app.Presentations.Count;$ii -ge 1;$ii--){$prior=$app.Presentations.Item($ii);if($prior.Path -eq '' -and $prior.Slides.Count -eq 1 -and $prior.Slides.Item(1).Shapes.Count -gt 0 -and $prior.Slides.Item(1).Shapes.Item(1).Name -eq 'Quantitative_panels_a_c_d_and_shared_legend'){$prior.Close()}};$p=$app.Presentations.Add(0);$p.PageSetup.SlideWidth=$w;$p.PageSetup.SlideHeight=$h;$slide=$p.Slides.Add(1,12)
$vector=$slide.Shapes.AddPicture($svg,0,-1,0,0,$w,$h);$vector.Name='Quantitative_panels_a_c_d_and_shared_legend'
$records=@()
foreach($item in $layout.items){
 $prefix='Native_free_body_'+$item.order
 if($item.type -eq 'patch'){
  $xs=@($item.x);$ys=@($item.y);$left=PX (($xs|Measure-Object -Minimum).Minimum);$right=PX (($xs|Measure-Object -Maximum).Maximum);$top=PY (($ys|Measure-Object -Maximum).Maximum);$bottom=PY (($ys|Measure-Object -Minimum).Minimum)
  $shape=$slide.Shapes.AddShape(1,$left,$top,($right-$left),($bottom-$top));$shape.Name=$prefix;$shape.Fill.Solid();$shape.Fill.ForeColor.RGB=(RGB $item.facecolor);SetLine $shape $item.edgecolor $item.width $item.linestyle
  $records+=@{source_order=$item.order;native='rectangle';name=$shape.Name;left=$left;top=$top;width=$right-$left;height=$bottom-$top}
 }elseif($item.type -eq 'line'){
  $xs=@($item.x);$ys=@($item.y)
  if($item.linestyle -ne 'none'){
   for($j=0;$j -lt $xs.Count-1;$j++){$shape=$slide.Shapes.AddLine((PX $xs[$j]),(PY $ys[$j]),(PX $xs[$j+1]),(PY $ys[$j+1]));$shape.Name=$prefix+'_line_'+$j;SetLine $shape $item.color $item.width $item.linestyle;$records+=@{source_order=$item.order;native='line';name=$shape.Name;x1=(PX $xs[$j]);y1=(PY $ys[$j]);x2=(PX $xs[$j+1]);y2=(PY $ys[$j+1])}}
  }
  if($item.marker -eq 'o'){
   for($j=0;$j -lt $xs.Count;$j++){$d=[single]$item.markersize;$shape=$slide.Shapes.AddShape(9,((PX $xs[$j])-$d/2),((PY $ys[$j])-$d/2),$d,$d);$shape.Name=$prefix+'_marker_'+$j;$face=$item.markerface;if($face -is [string]){$face=@(1,1,1)};$edge=$item.markeredge;if($edge -is [string]){$edge=$item.color};$shape.Fill.Solid();$shape.Fill.ForeColor.RGB=(RGB $face);SetLine $shape $edge $item.width '-';$records+=@{source_order=$item.order;native='circle';name=$shape.Name;cx=(PX $xs[$j]);cy=(PY $ys[$j]);diameter=$d}}
  }
 }elseif($item.type -eq 'text'){
  $x=PX $item.position[0];$y=PY $item.position[1];$tw=[single]202;$th=[single]11
  if($item.horizontal -eq 'left'){$left=$x;$align=1}elseif($item.horizontal -eq 'right'){$left=$x-$tw;$align=3}else{$left=$x-$tw/2;$align=2}
  if($item.vertical -eq 'top'){$top=$y}else{$top=$y-$th/2}
                                                                                            
  if($item.text -eq 'Port 1'){$left=PX 0.62;$top=(PY 0.84)-$th/2;$align=1;$tw=[single]50}
  $shape=$slide.Shapes.AddTextbox(1,$left,$top,$tw,$th);$shape.Name=$prefix+'_text';$shape.TextFrame.MarginLeft=0;$shape.TextFrame.MarginRight=0;$shape.TextFrame.MarginTop=0;$shape.TextFrame.MarginBottom=0;$shape.TextFrame.WordWrap=0;$shape.TextFrame.AutoSize=0;$shape.TextFrame.VerticalAnchor=3
  $t=$shape.TextFrame.TextRange;$t.Text=$item.text;$t.Font.Name='Times New Roman';$t.Font.Size=[single]$item.fontsize;$t.Font.Color.RGB=(RGB $item.color);$t.ParagraphFormat.Alignment=$align;$t.ParagraphFormat.SpaceBefore=0;$t.ParagraphFormat.SpaceAfter=0;$shape.Line.Visible=0;$shape.Fill.Visible=0;$shape.TextFrame2.AutoSize=0;$shape.Width=$tw;$shape.Height=$th;$shape.Left=[single]$left;$shape.Top=[single]$top
  $records+=@{source_order=$item.order;native='text';name=$shape.Name;text=$item.text;left=$left;top=$top;width=$tw;height=$th;font_pt=$item.fontsize}
 }else{throw ('Unimplemented native type '+$item.type)}
}
$p.SaveAs($base+'.pptx',24);$p.SaveAs($base+'.pdf',32);$fresh=$base+'.'+[Guid]::NewGuid().ToString('N')+'.emf';$slide.Export($fresh,'EMF');Move-Item -LiteralPath $fresh -Destination ($base+'.emf') -Force
$slide.Export($base+'_PowerPoint.png','PNG',1830,1250)
$report=[ordered]@{time=(Get-Date -Format o);application=$app.Name;version=$app.Version;source_json=$json;source_svg=$svg;source_svg_sha256=(Get-FileHash -LiteralPath $svg -Algorithm SHA256).Hash.ToLower();pptx=$base+'.pptx';pdf=$base+'.pdf';emf=$base+'.emf';slides=$p.Slides.Count;shape_count=$slide.Shapes.Count;native_shapes=$records;display_overrides=@{Port1='Text only at schematic x=0.62, y=0.84, left aligned. Original port geometry and source data unchanged.'};quantitative_svg_has_freebody_panel=$false;data_source_preserved=$base+'.fig'}
$p.Close()
$report|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $folder 'S33_actual_PowerPoint_combination_receipt.json') -Encoding UTF8
Write-Output ('PowerPoint native diagram and vector quantitative panels saved '+$base+'.pptx')
