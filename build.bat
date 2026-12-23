@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"

set "LOG=%~dp0build.log"
set "VENV=%~dp0.venv"
set "PY=%VENV%\Scripts\python.exe"

echo [Samurai PC Guardian] Build started > "%LOG%"
echo [INFO] Folder: %cd%>> "%LOG%"
echo [INFO] Time: %date% %time%>> "%LOG%"

if not exist "%PY%" (
    echo [INFO] Creating virtual environment...>> "%LOG%"
    py -3.12 -m venv "%VENV%" >> "%LOG%" 2>&1
    if errorlevel 1 py -3 -m venv "%VENV%" >> "%LOG%" 2>&1
    if errorlevel 1 py -m venv "%VENV%" >> "%LOG%" 2>&1
)

if not exist "%PY%" (
    echo [ERROR] Python virtual environment was not created.>> "%LOG%"
    echo Build failed. See build.log
    pause
    exit /b 1
)

echo [INFO] Upgrading pip...>> "%LOG%"
"%PY%" -m pip install --upgrade pip setuptools wheel >> "%LOG%" 2>&1

echo [INFO] Installing requirements...>> "%LOG%"
"%PY%" -m pip install -r requirements.txt >> "%LOG%" 2>&1

echo [INFO] Installing PyInstaller...>> "%LOG%"
"%PY%" -m pip install pyinstaller >> "%LOG%" 2>&1

echo [INFO] Running build.py...>> "%LOG%"
"%PY%" build.py >> "%LOG%" 2>&1
if errorlevel 1 (
    echo [ERROR] build.py failed.>> "%LOG%"
    echo Build failed. See build.log
    pause
    exit /b 1
)

echo [OK] Build complete.>> "%LOG%"
echo Build complete.
pause