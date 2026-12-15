@echo off
setlocal
cd /d "%~dp0"

set "PY_CMD="
if exist ".venv\Scripts\python.exe" (
    set "PY_CMD=.venv\Scripts\python.exe"
)
if not defined PY_CMD (
    where py >nul 2>nul
    if %errorlevel%==0 (
        py -3 --version >nul 2>nul
        if %errorlevel%==0 set "PY_CMD=py -3"
    )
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
    pause
    exit /b 1
)

%PY_CMD% mysql_console.py %*
if not %errorlevel%==0 (
    echo.
    pause
)
endlocal
