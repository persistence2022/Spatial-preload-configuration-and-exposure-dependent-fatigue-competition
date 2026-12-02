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
public static class FinalFigureApp { [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid cls,IntPtr reserved,[MarshalAs(UnmanagedType.IUnknown)] out object app); public static object Get(){var cls=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object app;GetActiveObject(ref cls,IntPtr.Zero,out app);return app;} }
'@
function GetPowerPoint {
 try{$a=[FinalFigureApp]::Get();$null=$a.Presentations.Count;return $a}catch{
  Start-Process -FilePath $PowerPointPath -ArgumentList '/automation' -WindowStyle Hidden
  for($k=0;$k -lt 30;$k++){Start-Sleep -Milliseconds 500;try{$a=[FinalFigureApp]::Get();$null=$a.Presentations.Count;return $a}catch{}}
 }
 throw 'Cannot acquire Microsoft PowerPoint'
}
$a=GetPowerPoint
$stem=Join-Path $out 'Figure_1_Methodology'
$path=$stem+'.pptx'
$before=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
$p=$a.Presentations.Open($path,-1,0,0)
if($p.Slides.Count -ne 1){throw 'Single-slide figure required'}
$p.SaveAs(($stem+'.pdf'),32)
$p.Slides.Item(1).Export(($stem+'.emf'),'EMF')
$w=[single]$p.PageSetup.SlideWidth;$h=[single]$p.PageSetup.SlideHeight
$p.Slides.Item(1).Export(($stem+'_preview.png'),'PNG',1600,[int](1600*$h/$w))
$p.Close()
$after=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
if($before -ne $after){throw 'Read-only export changed source'}
Write-Output 'Exported methodology PDF and EMF'
