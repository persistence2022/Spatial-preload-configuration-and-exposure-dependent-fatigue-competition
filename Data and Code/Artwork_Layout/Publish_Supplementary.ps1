param([string]$InputDirectory, [string]$Destination, [int[]]$Panels=@(9,10,13,14,15,18,20,22,26,27,33,38))
$ErrorActionPreference='Stop'
Add-Type -TypeDefinition 'using System;using System.Runtime.InteropServices;public static class ArtPpt {[DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app);public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;}}'
function Get-PublicationPowerPoint {
try{$app=[ArtPpt]::Get()}catch{
 $exe=Join-Path $env:ProgramFiles 'Microsoft Office\root\Office16\POWERPNT.EXE'
 Start-Process -FilePath $exe -ArgumentList '/automation' -WindowStyle Hidden
 for($i=0;$i -lt 30;$i++){Start-Sleep -Milliseconds 500;
try{$app=[ArtPpt]::Get();break}catch{}}
}
if($app.Name -ne 'Microsoft PowerPoint'){throw 'PowerPoint is required.'}
return $app
}
$InputDirectory=[IO.Path]::GetFullPath($InputDirectory)
$Destination=[IO.Path]::GetFullPath($Destination)
if($Destination -eq $InputDirectory){throw 'Specify a separate output directory.'}
[void][IO.Directory]::CreateDirectory($Destination)
$created=[Collections.Generic.List[object]]::new()
try {
foreach($n in $Panels){
 $stem="FigureS{0:D2}" -f $n
 $source=Join-Path $InputDirectory "$stem.svg"
 $out=Join-Path $Destination "$stem"
 $temp=Join-Path $Destination ("$stem." + [Guid]::NewGuid().ToString('N')+'.emf')
 [xml]$xml=Get-Content -LiteralPath $source -Raw -Encoding utf8
 $v=$xml.DocumentElement.GetAttribute('viewBox') -split '[ ,]+'
 if($v.Count -ne 4){throw 'SVG viewBox is required.'}
 $w=[single]$v[2];$h=[single]$v[3]
 $app=Get-PublicationPowerPoint
 $deck=$app.Presentations.Add(0)
 $created.Add($deck)
 Write-Output "Reading $stem"
  $deck.PageSetup.SlideWidth=$w;$deck.PageSetup.SlideHeight=$h
  $s=$deck.Slides.Add(1,12);$q=$s.Shapes.AddPicture($source,0,-1,0,0,$w,$h)
  $deck.SaveAs($out+'.pdf',32)
  $q.Export($temp,5)
  [IO.File]::Copy($temp,$out+'.emf',$true)
  Write-Output "$stem $w $h"
}
}finally{foreach($item in $created){try{$item.Close()}catch{Write-Output $_.Exception.Message}}}
