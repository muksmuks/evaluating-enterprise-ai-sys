# Set up everything the follow-along exercises need (Windows PowerShell).
#   .\setup.ps1                 uses "py -3"; pass -Python C:\path\to\python.exe to choose another
param([string]$Python = "py")
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

& $Python -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] < (3,14) else 'Python 3.10 to 3.13 is needed')"

Write-Host "1/4  Creating the virtual environment in .venv"
if (-not (Test-Path .venv)) { & $Python -m venv .venv }
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --quiet --upgrade pip

Write-Host "2/4  Installing the packages (a few minutes the first time)"
& $py -m pip install --quiet -r requirements.txt

Write-Host "3/4  Registering the notebook kernel 'Python (Kestrelmark)'"
& $py -m ipykernel install --user --name kestrelmark --display-name "Python (Kestrelmark)" | Out-Null

Write-Host "4/4  Downloading the embedding model and checking the environment"
& $py -m kestrel_env.check

Write-Host ""
Write-Host "Ready. To start the notebooks:"
Write-Host "    .\.venv\Scripts\Activate.ps1"
Write-Host "    jupyter lab exercises\"
