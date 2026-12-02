$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$figureRoot=Join-Path $PSScriptRoot 'figures'
$previewRoot=Join-Path $PSScriptRoot 'validation/emf_previews'
New-Item -ItemType Directory -Path $previewRoot -Force | Out-Null
foreach($entry in Get-ChildItem -LiteralPath $figureRoot -Filter '*.emf') {
 $src=[Drawing.Image]::FromFile($entry.FullName)
 $bmp=[Drawing.Bitmap]::new($src.Width*2,$src.Height*2)
 $g=[Drawing.Graphics]::FromImage($bmp)
 $g.Clear([Drawing.Color]::White)
 $g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
 $g.DrawImage($src,0,0,$bmp.Width,$bmp.Height)
 $bmp.Save((Join-Path $previewRoot ($entry.BaseName+'.png')),[Drawing.Imaging.ImageFormat]::Png)
 $g.Dispose();$bmp.Dispose();$src.Dispose()
}
Write-Output 'Rendered all native EMF figures with Windows GDI+'
