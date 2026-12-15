@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   Flexora - PC Club Booking ^& Management System
echo ============================================================
echo.

set "PY_CMD="
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 --version >nul 2>nul
    if %errorlevel%==0 set "PY_CMD=py -3"
)
if not defined PY_CMD (
    where python >nul 2>nul
    if %errorlevel%==0 set "PY_CMD=python"
)
if not defined PY_CMD (
    where python3 >nul 2>nul
    if %errorlevel%==0 set "PY_CMD=python3"
)

if not defined PY_CMD (
    echo [Error] Python 3 was not found on this computer.
    echo Please install Python 3 from https://www.python.org/downloads/
    echo ^(Check "Add Python to PATH" during installation.^)
    echo.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [Setup] Creating virtual environment ^(.venv^)...
    %PY_CMD% -m venv .venv >nul 2>nul
)

if exist ".venv\Scripts\python.exe" (
    set "RUN_PY=.venv\Scripts\python.exe"
) else (
    set "RUN_PY=%PY_CMD%"
)

%RUN_PY% -c "import flask, pymysql, dotenv, cryptography" >nul 2>nul
if not %errorlevel%==0 (
    echo [Setup] Installing required Python packages...
    %RUN_PY% -m pip install -r app\requirements.txt
    if not %errorlevel%==0 (
        echo.
        echo [Error] Could not install Python packages. Check internet connection.
        pause
        exit /b 1
    )
)

%RUN_PY% run.py %*
if not %errorlevel%==0 (
    echo.
    pause
)
endlocal
