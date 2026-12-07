$ErrorActionPreference = "Stop"

Write-Host "Installing PyInstaller..." -ForegroundColor Cyan
python -m pip install --upgrade pyinstaller

Write-Host "Building AegisData-Core.exe in project root..." -ForegroundColor Cyan
python -m PyInstaller --onefile --clean --name "AegisData-Core" --distpath "." --workpath "build_tmp" --specpath "build_tmp" scripts/launcher.py

if (Test-Path "build_tmp") {
    Remove-Item -Recurse -Force "build_tmp"
}

Write-Host "SUCCESS! Double-click 'AegisData-Core.exe' in the root folder to start the platform." -ForegroundColor Green