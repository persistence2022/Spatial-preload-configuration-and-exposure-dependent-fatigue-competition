param([string]$FigureID)
$ErrorActionPreference='Stop'
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class PaperFiguresNative {
 [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app);
 public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;}
}
'@
try{$app=[PaperFiguresNative]::Get()}catch{
 Start-Process -FilePath (Join-Path $env:ProgramFiles 'Microsoft Office\root\Office16\POWERPNT.EXE') -ArgumentList '/automation' -WindowStyle Hidden
 for($i=0;$i -lt 30;$i++){Start-Sleep -Milliseconds 500;try{$app=[PaperFiguresNative]::Get();break}catch{}}
}
if($app.Name -ne 'Microsoft PowerPoint'){
 Start-Process -FilePath (Join-Path $env:ProgramFiles 'Microsoft Office\root\Office16\POWERPNT.EXE') -ArgumentList '/automation' -WindowStyle Hidden
 for($i=0;$i -lt 30;$i++){Start-Sleep -Milliseconds 500;try{$app=[PaperFiguresNative]::Get();if($app.Name -eq 'Microsoft PowerPoint'){break}}catch{}}
}
if($app.Name -ne 'Microsoft PowerPoint'){throw 'Actual Microsoft PowerPoint required'}
$appName=$app.Name;$appVersion=$app.Version;$before=$app.Presentations.Count
$app.DisplayAlerts=1
function Rgb([string]$h){[Convert]::ToInt32($h.Substring(0,2),16)+256*[Convert]::ToInt32($h.Substring(2,2),16)+65536*[Convert]::ToInt32($h.Substring(4,2),16)}
$layouts=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'publication_layouts.json') -Raw -Encoding utf8|ConvertFrom-Json
$records=@()
$geometry=$app.Presentations.Open((Join-Path $PSScriptRoot 'assets/source_tower_and_joint.pptx'),0,0,0)
function NormalizeGeometry($g){if($g.Type -eq 6){foreach($ch in $g.GroupItems){NormalizeGeometry $ch}}else{if($g.Line.Visible -eq -1){$g.Line.Weight=0.65}}}

foreach($fig in $layouts){ if($FigureID -and $fig.id -ne $FigureID){continue}
 $p=$app.Presentations.Add(0);$p.PageSetup.SlideWidth=$fig.width;$p.PageSetup.SlideHeight=$fig.height
 $s=$p.Slides.Add(1,12);$s.FollowMasterBackground=0;$s.Background.Fill.ForeColor.RGB=16777215
 foreach($obj in $fig.objects){
  if($obj.kind -eq 'native_group'){
   $geometry.Slides.Item(1).Shapes.Item([int]$obj.group).Copy()
   $rg=$s.Shapes.Paste();$sh=$rg.Item(1);$sh.LockAspectRatio=-1;$sh.Height=[single]$obj.h;$sh.Left=[single]$obj.x;$sh.Top=[single]$obj.y
   NormalizeGeometry $sh
  }elseif($obj.kind -eq 'text' -or $obj.kind -eq 'math'){
   $sh=$s.Shapes.AddTextbox(1,[single]$obj.x,[single]$obj.y,[single]$obj.w,[single]$obj.h)
   $tf=$sh.TextFrame;$tf.MarginLeft=0;$tf.MarginRight=0;$tf.MarginTop=0;$tf.MarginBottom=0;$tf.AutoSize=0;$tf.WordWrap=0
   $tr=$tf.TextRange;$tr.Text=$obj.text.Replace("`n","`r");$tr.Font.Name='Times New Roman';$tr.Font.Size=[single]$obj.size;$tr.Font.Color.RGB=Rgb $obj.color;$tr.Font.Bold=$(if($obj.bold){-1}else{0});$tr.Font.Italic=$(if($obj.italic){-1}else{0});$tr.ParagraphFormat.Alignment=$obj.align;$tr.ParagraphFormat.SpaceAfter=0;$tr.ParagraphFormat.SpaceBefore=0
   $sh.TextFrame2.AutoSize=0;$sh.Width=[single]$obj.w;$sh.Height=[single]$obj.h
  }elseif($obj.kind -eq 'line'){
   $sh=$s.Shapes.AddConnector(1,[single]$obj.x,[single]$obj.y,[single]$obj.x2,[single]$obj.y2);$sh.Line.ForeColor.RGB=Rgb $obj.color;$sh.Line.Weight=[single]$obj.width
   if($obj.arrow){$sh.Line.EndArrowheadStyle=3};if($obj.dash){$sh.Line.DashStyle=4}
  }else{
   $typ=1;if($obj.kind -eq 'ellipse'){$typ=9}elseif($obj.round){$typ=5}
   $sh=$s.Shapes.AddShape($typ,[single]$obj.x,[single]$obj.y,[single]$obj.w,[single]$obj.h);$sh.Fill.Solid();$sh.Fill.ForeColor.RGB=Rgb $obj.fill;$sh.Line.ForeColor.RGB=Rgb $obj.stroke;$sh.Line.Weight=$(if($null -ne $obj.weight){[single]$obj.weight}else{0.65})
   if($typ -eq 5){try{$sh.Adjustments.Item(1)=0.04}catch{}}
  }
  $sh.Name=$obj.name
 }
 $pptx=Join-Path $PSScriptRoot ($fig.id+'.pptx');$pdf=Join-Path $PSScriptRoot ($fig.id+'.pdf')
 $p.SaveAs($pptx,24);$p.SaveAs($pdf,32);$s.Export((Join-Path $PSScriptRoot ($fig.id+'.png')),'PNG',2000,([int]($fig.height*2)))
 $emf=$true;try{$emfpath=Join-Path $PSScriptRoot ($fig.id+'.emf');if(Test-Path -LiteralPath $emfpath){Remove-Item -LiteralPath $emfpath};$s.Export($emfpath,'EMF')}catch{$emf=$false}
                                                                 
 $r=[ordered]@{figure=$fig.id;source=$pptx;pdf=$pdf;emf_exported=$emf;slides=$p.Slides.Count;objects=@()}
 foreach($sh in $p.Slides.Item(1).Shapes){$row=[ordered]@{name=$sh.Name;type=[int]$sh.Type;connector=[int]$sh.Connector;left=$sh.Left;top=$sh.Top;width=$sh.Width;height=$sh.Height};if($sh.HasTextFrame -eq -1 -and $sh.TextFrame.HasText -eq -1){$row.text=$sh.TextFrame.TextRange.Text;$row.bound_width=$sh.TextFrame.TextRange.BoundWidth;$row.bound_height=$sh.TextFrame.TextRange.BoundHeight;$row.font=$sh.TextFrame.TextRange.Font.Name};$r.objects+=@($row)}
 $p.Close();$records+=@($r)
}
$geometry.Close()
                                                                               
[ordered]@{time=(Get-Date -Format o);application=$appName;version=$appVersion;presentations_before=$before;operation='Actual native PowerPoint creation, save and export';figures=$records}|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $PSScriptRoot ('native_execution_'+$FigureID+'.json')) -Encoding utf8
Write-Output ('Created and exported '+$records.Count+' figures in '+$appName+' '+$appVersion)



