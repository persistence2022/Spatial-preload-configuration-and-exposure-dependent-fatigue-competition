param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$OutputDirectory,[Parameter(Mandatory=$true)][string]$WorkDirectory)
$ErrorActionPreference='Stop'
$before=(Get-FileHash -LiteralPath $Source).Hash
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class GraphicalAbstractExport { [DllImport("oleaut32.dll",PreserveSig=false)] public static extern void GetActiveObject(ref Guid g,IntPtr p,[MarshalAs(UnmanagedType.IUnknown)] out object a); public static object Get(){var g=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object a;GetActiveObject(ref g,IntPtr.Zero,out a);return a;}}
'@
try{$app=[GraphicalAbstractExport]::Get()}catch{
 Start-Process -FilePath (Join-Path $env:ProgramFiles 'Microsoft Office\root\Office16\POWERPNT.EXE') -ArgumentList '/automation' -WindowStyle Hidden
 for($i=0;$i -lt 30;$i++){Start-Sleep -Milliseconds 500;try{$app=[GraphicalAbstractExport]::Get();break}catch{}}
}
$p=$app.Presentations.Open($Source,-1,0,0)
if($app.Name -ne 'Microsoft PowerPoint'){throw 'Actual Microsoft PowerPoint required'}
$applicationName=$app.Name;$applicationVersion=$app.Version
if($p.ReadOnly -ne -1){throw 'Expected read-only PowerPoint open'}
$s=$p.Slides.Item(1)
$p.SaveAs((Join-Path $OutputDirectory 'Graphical_Abstract.pdf'),32)
$s.Export((Join-Path $OutputDirectory 'Graphical_Abstract.png'),'PNG',6000,2400)
$s.Export((Join-Path $WorkDirectory 'Graphical_Abstract_preview.png'),'PNG',500,200)
$p.Close()
if((Get-FileHash -LiteralPath $Source).Hash -ne $before){throw 'Source bytes changed during export'}
Write-Output ('Exported editable source using '+$applicationName+' '+$applicationVersion)
