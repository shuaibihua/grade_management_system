@echo off
setlocal
cd /d "%~dp0"

set VENV_PY=.venv\Scripts\python.exe

if exist "%VENV_PY%" (
    "%VENV_PY%" --version >nul 2>nul
    if errorlevel 1 (
        echo Existing virtual environment is not usable. Recreating...
        rmdir /s /q .venv
    )
)

if not exist "%VENV_PY%" (
    echo Creating virtual environment...
    where py >nul 2>nul
    if %errorlevel%==0 (
        py -3 -m venv .venv
    ) else (
        python -m venv .venv
    )
)

if not exist "%VENV_PY%" (
    echo Python virtual environment was not created. Please install Python 3.10+.
    exit /b 1
)

"%VENV_PY%" -m pip --version >nul 2>nul
if errorlevel 1 (
    echo pip is missing in the virtual environment. Trying to install pip...
    "%VENV_PY%" -m ensurepip --upgrade
)

"%VENV_PY%" -m pip --version >nul 2>nul
if errorlevel 1 (
    echo pip is still unavailable.
    echo Please install Python from https://www.python.org/downloads/ and enable "pip" and "Add python.exe to PATH".
    exit /b 1
)

"%VENV_PY%" -m pip install --upgrade pip
"%VENV_PY%" -m pip install -r requirements.txt

set HOST=127.0.0.1
set PORT=5000
set FLASK_DEBUG=0

echo.
echo App URL: http://127.0.0.1:5000
echo Default account: admin / admin123
echo.
"%VENV_PY%" run.py
