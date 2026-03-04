$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

Write-Host '[build-backend] checking pyinstaller...'
$pyinstallerOk = $false
try {
  python -m PyInstaller --version | Out-Null
  $pyinstallerOk = $true
} catch {
  $pyinstallerOk = $false
}

if (-not $pyinstallerOk) {
  Write-Host '[build-backend] installing pyinstaller...'
  python -m pip install pyinstaller
}

Write-Host '[build-backend] building backend executable...'
python -m PyInstaller `
  --noconfirm `
  --clean `
  --onedir `
  --name backend `
  --distpath backend-dist `
  --workpath backend-build `
  --specpath backend-build `
  backend_entry.py

Write-Host '[build-backend] done.'
