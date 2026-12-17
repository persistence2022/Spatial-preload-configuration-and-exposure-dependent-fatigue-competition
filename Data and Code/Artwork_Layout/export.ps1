param([Parameter(Mandatory=$true)][string]$OutputDirectory,[string]$PowerPointPath='')
$ErrorActionPreference='Stop'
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
public static class FinalFigureApp { [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app); public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;} }
'@
function GetPowerPoint {
 try{$a=[FinalFigureApp]::Get();$null=$a.Presentations.Count;return $a}catch{
  Start-Process -FilePath $PowerPointPath -ArgumentList '/automation' -WindowStyle Hidden
  for($k=0;$k -lt 30;$k++){Start-Sleep -Milliseconds 500;try{$a=[FinalFigureApp]::Get();$null=$a.Presentations.Count;return $a}catch{}}
 }
 throw 'Cannot acquire Microsoft PowerPoint'
}
$notes=@{
Figure01=@'
The tower and joint geometry comes from original_method.pptx. Main-bolt positions and nominal forces follow preload_positions.csv. The six lower-preload bolts in each matched layout occupy the amber sector.
Panel (a) compares equilibrated layouts. Panel (b) shows the prescribed finite block and the mean–range cells in spectrum_weights.csv. Mapped excursions retrace one branch. The weight parameter interpolates between equal-cell and source-count weighting.
Panel (c) uses fixed material points. EC3, F1 and W3 specify bolt resistance. The DNV and IIW weld stress definitions use the DNV D curve.
Panel (d) compares population maxima after pointwise accumulation. The two endpoint contributions on each exposure line belong to the same material point.
Panel (e) identifies the equilibrium, resolution, loading-branch, rainflow and envelope checks, paired perturbations and capacity scenarios.
'@
Figure03=@'
Panel (a) shows fixed section directions in LS2-1. A is on main bolt 03 at element 30 and integration point 1, at −177.5°. B is on main bolt 16 at element 160 and integration point 1, at −2.5°.
Panel (b) uses fixed_point_contribution_matrix.csv and fixed_point_envelope_detail.csv. The W3 example compares 34,560 main-bolt points on the descending branch at a nominal preload ratio of 0.30. The amber entries are the maxima in the equal-bin and source-count columns at the exposure intersection.
Panels (c) and (d) use spatial_population_example.csv. The matched finite-block layouts share the nominal preload histogram. EC3 defines bolt resistance and the DNV sector search gives the weld response. The two bolt populations exchange rank, while weld damage remains largest in both layouts.
'@
FigureS34=@'
The KK joint geometry follows the main structural drawings. The 24 main bolts clamp the flange, and the 72 side bolts form the second bolt population.
The local section axes identify a fixed bolt fibre. A fixed station and stress direction define each weld stress history.
Cycles are counted at each location. Summing the cycle fractions gives the local Miner damage before the maximum is selected within the corresponding population.
'@
Graphical_Abstract=@'
The tower and KK joint geometry and the competition equation are native objects from source_native.pptx. The bolt positions and nominal forces are listed in preload_positions.csv. Both equilibrated layouts have a nominal mean of 558.6 kN.
The load block traverses the two extrema at +5 and −5. The central plot uses spatial_comparison.csv. The horizontal axis gives the competition index at 225° minus that at 45°. The vertical axis gives the percentage change in joint damage relative to 45°. The 12 matched comparisons combine three bolt resistance choices with four weld stress definitions. The bolt-to-weld damage ratio increases in all 12 pairs. Control shifts from welds to main bolts in the four W3 assessments. Peak joint damage falls in the other eight assessments.
The competition index is the natural logarithm of the maximum bolt damage divided by weld damage. The subscripts m, s and w denote main bolts, side bolts and welds.
Mapped exposures use Load_domain/Results/paired_controllers.csv. Both maps, two weightings, three bolt resistance curves and four weld definitions give 48 paired comparisons.
The right plot uses exposure_segments.csv, exposure_plot.csv and exposure_summary.csv. The main-bolt case uses W3 resistance, the descending branch and a nominal preload ratio of 0.30. Equal-bin and source-count weights are mixed over 1516 occupied cells.
The blue line selects the largest accumulated point damage. The dotted line mixes the two endpoint maxima independently. The peak relative overestimate is 49.7400% at a source-count mixture fraction of approximately 0.99994819.
'@
}
function Set-ScientificLabels($items,$stem) {
 foreach($itemShape in $items) {
    if($itemShape.Type -eq 6){Set-ScientificLabels $itemShape.GroupItems $stem;continue}
    if($stem -eq 'Figure01'){
       switch($itemShape.Name) {
         'finite_name' {$itemShape.TextFrame.TextRange.Text='High-amplitude block'}
         'path_order' {$itemShape.TextFrame.TextRange.Text='Two ordered ramps'}
         'mapped_name' {$itemShape.TextFrame.TextRange.Text='Spectrum excursions'}
         'branches' {$itemShape.TextFrame.TextRange.Text='Retrace either branch'}
       }
    }
    if($stem -eq 'Graphical_Abstract'){
       switch($itemShape.Name) {
         'Subject' {$itemShape.TextFrame.TextRange.Text='Bolted and welded KK joint in a lattice wind turbine tower'}
         'spatial_panel' {$itemShape.TextFrame.TextRange.Text='High-amplitude block'}
         'spatial_result' {$itemShape.TextFrame.TextRange.Text="Welds to main bolts in 4 of 12"+[char]13+"All four used cut-thread resistance";$itemShape.TextFrame.TextRange.Font.Size=25}
         'spatial_basis' {$itemShape.TextFrame.TextRange.Text='Peak joint damage fell in the other eight'}
         'exposure_condition' {$itemShape.TextFrame.TextRange.Text='Uniform 30% main-bolt preload'+[char]13+'Descending branch, W3 resistance'}
       }
    }
 }
}
function Set-StudySlide($slide,$stem) {
 Set-ScientificLabels $slide.Shapes $stem
 if($stem -eq 'Graphical_Abstract'){
    $lbl=$null
    foreach($it in $slide.Shapes){if($it.Name -eq 'Mapped comparison'){$lbl=$it}}
    if(!$lbl){$lbl=$slide.Shapes.AddTextbox(1,18,830,451,66);$lbl.Name='Mapped comparison'}
    $tf=$lbl.TextFrame;$tf.AutoSize=0;$tf.MarginTop=0;$tf.MarginBottom=0;$tf.MarginLeft=0;$tf.MarginRight=0
    $tf.TextRange.Text="Mapped spectrum, 1516 cells"+[char]13+"No group change in 48 comparisons"
    $tf.TextRange.ParagraphFormat.Alignment=2
    $tf.TextRange.Font.Name="Times New Roman";$tf.TextRange.Font.Size=24;$tf.TextRange.Font.Color.RGB=0x4c3617
    $tf.TextRange.Paragraphs(1,1).Font.Bold=-1
 }
}


$created=[Collections.Generic.List[object]]::new()
try{
foreach($item in Get-ChildItem -LiteralPath $out -File -Filter '*.pptx' | Where-Object { $_.BaseName -in 'Graphical_Abstract','Figure03','Figure01','FigureS34' } | Sort-Object Name -Descending){
 $stem = [System.IO.Path]::Combine($out,$item.BaseName)
 $p=$null
 Write-Output ('Opening '+$item.BaseName)
 for($i=0;$i -lt 3;$i++){
  try{$a=GetPowerPoint;$p=$a.Presentations.Open($item.FullName,0,0,0);$created.Add($p);break}catch{Write-Output $_.Exception.Message;Start-Sleep -Milliseconds 600}
 }
 if(-not $p){throw ('Open failed '+$item.BaseName)}
  $s=$p.Slides.Item(1)
  foreach($sh in $s.Shapes){
   if($sh.Name -in 'Title','Subject','structural_context','spatial_panel','method_panel'){$sh.TextFrame.TextRange.Font.Name='Times New Roman'}
   if($sh.Name.StartsWith('panel_')){$sh.TextFrame.TextRange.Font.Name='Times New Roman';$sh.TextFrame.TextRange.Font.Bold=-1}
  }
  Set-StudySlide $s $item.BaseName
  $s.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text = $notes[$item.BaseName].Replace([string][char]13,'').Replace([char]10,[char]13)
  $p.Save()
  $p.SaveAs(($stem+'.pdf'),32)
  $s.Export(($stem+'.emf'),'EMF')
  Write-Output ($item.BaseName+' '+$p.PageSetup.SlideWidth+' '+$p.PageSetup.SlideHeight+' '+$s.Shapes.Count)
}
}finally{foreach($item in $created){try{$item.Close()}catch{Write-Output $_.Exception.Message}}}
