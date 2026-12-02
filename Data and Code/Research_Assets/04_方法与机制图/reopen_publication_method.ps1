param([Parameter(Mandatory=$true)][string]$FigureID)
$ErrorActionPreference='Stop'
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class FigureReopen { [DllImport("oleaut32.dll", PreserveSig=false)] public static extern void GetActiveObject(ref Guid c,IntPtr r,[MarshalAs(UnmanagedType.IUnknown)] out object p);public static object Get(){Guid c=new Guid("91493441-5A91-11CF-8700-00AA0060263B");object p;GetActiveObject(ref c,IntPtr.Zero,out p);return p;}}
'@
try{$a=[FigureReopen]::Get()}catch{Start-Process -FilePath (Join-Path $env:ProgramFiles 'Microsoft Office\root\Office16\POWERPNT.EXE') -ArgumentList '/automation' -WindowStyle Hidden;Start-Sleep -Seconds 2;$a=[FigureReopen]::Get()}
if($a.Name -ne 'Microsoft PowerPoint'){throw 'Actual Microsoft PowerPoint required'}
$before=$a.Presentations.Count
$path=Join-Path $PSScriptRoot ($FigureID+'.pptx')
$pres=$a.Presentations.Open($path,0,0,0)
$result=[ordered]@{time=(Get-Date -Format o);application=$a.Name;version=$a.Version;operation='Actual native read-only reopen';opened_file=$path;slides=$pres.Slides.Count;presentations_before=$before;objects=@()}
foreach($s in $pres.Slides){foreach($sh in $s.Shapes){$row=[ordered]@{slide=$s.SlideIndex;name=$sh.Name;type=[int]$sh.Type;connector=[int]$sh.Connector;left=$sh.Left;top=$sh.Top;width=$sh.Width;height=$sh.Height};if($sh.HasTextFrame -eq -1 -and $sh.TextFrame.HasText -eq -1){$row.text=$sh.TextFrame.TextRange.Text;$row.bound_width=$sh.TextFrame.TextRange.BoundWidth;$row.bound_height=$sh.TextFrame.TextRange.BoundHeight;$row.font=$sh.TextFrame.TextRange.Font.Name};$result.objects+=@($row)}}
$emf=Join-Path $PSScriptRoot ($FigureID+'.emf')
                                                                                         
                                                                                          
if(Test-Path -LiteralPath $emf){Remove-Item -LiteralPath $emf}
$pres.Slides.Item(1).Export($emf,'EMF')
$pres.SaveAs($path,24)
$pres.SaveAs((Join-Path $PSScriptRoot ($FigureID+'.pdf')),32)
$pres.Slides.Item(1).Export((Join-Path $PSScriptRoot ($FigureID+'.png')),'PNG',2300,[int](2300*$pres.PageSetup.SlideHeight/$pres.PageSetup.SlideWidth))
$result.emf_reexported_from_reopened_source=$true
$pres.Close()
$result|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $PSScriptRoot ('native_readback_'+$FigureID+'.json')) -Encoding utf8
Write-Output ('Reopened and inspected '+$result.objects.Count+' native objects in '+$result.application+' '+$result.version)
