@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto launcher
echo Python 3.10+ and Python Launcher py required: https://www.python.org/downloads/windows/
if "%~1"=="" pause
exit /b 1
:launcher
py -3 tools\setup_student.py %*
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" (
    echo Setup failed. See the message above and rerun.
    if "%~1"=="" pause
)
exit /b %RESULT%
