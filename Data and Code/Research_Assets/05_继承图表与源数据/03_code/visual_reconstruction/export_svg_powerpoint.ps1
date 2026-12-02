param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$OutputBase)
$ErrorActionPreference='Stop'
Add-Type -TypeDefinition 'using System;using System.Runtime.InteropServices;public static class PublicationPowerPoint {[DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app);public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;}}'
try{$app=[PublicationPowerPoint]::Get()}catch{
 $exe=Join-Path ${env:ProgramFiles} 'Microsoft Office\root\Office16\POWERPNT.EXE'
 Start-Process -FilePath $exe -ArgumentList '/automation' -WindowStyle Hidden
 for($i=0;$i -lt 30;$i++){Start-Sleep -Milliseconds 500;try{$app=[PublicationPowerPoint]::Get();break}catch{}}
}
if($app.Name -ne 'Microsoft PowerPoint'){throw 'Actual Microsoft PowerPoint required'}
$sourceFull=[IO.Path]::GetFullPath($Source);$targetFull=[IO.Path]::GetFullPath($OutputBase)
if([IO.Path]::GetExtension($sourceFull) -ne '.svg'){throw 'SVG source is required'}
$app.DisplayAlerts=1
$freshEmf=$targetFull+'.'+[Guid]::NewGuid().ToString('N')+'.emf'
if(Test-Path -LiteralPath $freshEmf){throw 'Fresh export path unexpectedly exists'}
if([IO.Path]::GetExtension($sourceFull) -eq '.pptx'){
 $p=$app.Presentations.Open($sourceFull,0,0,0)
 if($p.Slides.Count -ne 1){$p.Close()
Move-Item -LiteralPath $freshEmf -Destination ($targetFull+'.emf') -Force;throw 'A figure source must have one slide'}
 $p.SaveAs($targetFull+'.pdf',32)
 $p.Slides.Item(1).Export($freshEmf,'EMF')
}else{
 [xml]$xml=Get-Content -LiteralPath $sourceFull -Raw -Encoding utf8
 $v=$xml.DocumentElement.GetAttribute('viewBox') -split '[ ,]+'
 if($v.Count -ne 4){throw 'SVG viewBox is required'}
 $w=[single]$v[2];$h=[single]$v[3]
 $p=$app.Presentations.Add(0);$p.PageSetup.SlideWidth=$w;$p.PageSetup.SlideHeight=$h
 $s=$p.Slides.Add(1,12);$q=$s.Shapes.AddPicture($sourceFull,0,-1,0,0,$w,$h)
 $p.SaveAs($targetFull+'.pdf',32);$q.Export($freshEmf,5)
}
$p.Close()
Move-Item -LiteralPath $freshEmf -Destination ($targetFull+'.emf') -Force
Write-Output ('Actual Microsoft PowerPoint exported '+$sourceFull)

