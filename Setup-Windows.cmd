@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto launcher
python -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 goto python
echo Python 3.10+ required: https://www.python.org/downloads/windows/
pause
exit /b 1
:launcher
py -3 tools\setup_student.py %*
goto done
:python
python tools\setup_student.py %*
:done
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" (
    echo Setup failed. See the message above and rerun.
    pause
)
exit /b %RESULT%
