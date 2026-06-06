Set-Location $PSScriptRoot

$venvPython = ".venv\Scripts\python.exe"

if (Test-Path $venvPython) {
    & $venvPython --version *> $null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Existing virtual environment is not usable. Recreating..."
        Remove-Item -Recurse -Force .venv
    }
}

if (-not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment..."
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 -m venv .venv
    } else {
        & python -m venv .venv
    }
}

if (-not (Test-Path $venvPython)) {
    Write-Error "Python virtual environment was not created. Please install Python 3.10+."
    exit 1
}

& $venvPython -m pip --version *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "pip is missing in the virtual environment. Trying to install pip..."
    & $venvPython -m ensurepip --upgrade
}

& $venvPython -m pip --version *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Error "pip is still unavailable. Please install Python from https://www.python.org/downloads/ and enable 'pip' and 'Add python.exe to PATH'."
    exit 1
}

& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r requirements.txt

$env:HOST = "127.0.0.1"
$env:PORT = "5000"
$env:FLASK_DEBUG = "0"

Write-Host ""
Write-Host "App URL: http://127.0.0.1:5000"
Write-Host "Default account: admin / admin123"
Write-Host ""
& $venvPython run.py
