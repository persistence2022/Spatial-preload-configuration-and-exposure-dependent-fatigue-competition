param([string]$Root=(Split-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) -Parent),[string]$Matlab='matlab',[string]$Python='python')
$ErrorActionPreference='Stop'
$escapedRoot=$Root.Replace("'","''");$escapedCode=$PSScriptRoot.Replace("'","''")
& $Matlab -batch "addpath('$escapedCode');export_S33_native_panel('$escapedRoot');"
if($LASTEXITCODE -ne 0){throw 'MATLAB quantitative source extraction failed'}
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build_S33_powerpoint_combination.ps1') -Root $Root
if($LASTEXITCODE -ne 0){throw 'Native PowerPoint construction failed'}
& $Python (Join-Path $PSScriptRoot 'bind_S33_exact_vector_layer.py') --root $Root
if($LASTEXITCODE -ne 0){throw 'Exact quantitative vector binding failed'}
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'reopen_S33_powerpoint.ps1') -Root $Root
if($LASTEXITCODE -ne 0){throw 'Actual PowerPoint final export failed'}
& $Python (Join-Path $PSScriptRoot 'finalize_S33_powerpoint.py') --root $Root
if($LASTEXITCODE -ne 0){throw 'Final combination verification failed'}
