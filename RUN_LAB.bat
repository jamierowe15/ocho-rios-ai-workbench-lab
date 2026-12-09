@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Ocho Rios AI Workbench Lab
echo.
echo  ==============================================================
echo    OCHO RIOS AI WORKBENCH LAB
echo    Procurement agent - HR copilot - Legal clause review
echo  ==============================================================
echo.

rem ---- 1. Find Python 3.10+ ----
set "PYEXE="
where py >nul 2>&1 && set "PYEXE=py -3"
if not defined PYEXE where python >nul 2>&1 && set "PYEXE=python"
if not defined PYEXE goto :nopython
%PYEXE% -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" || goto :nopython

rem ---- 2. Node.js check (frontends) ----
where npm >nul 2>&1 || (
  echo  [WARN] Node.js not found. React and Angular checks will be SKIPPED.
  echo         Install from https://nodejs.org then run RUN_LAB.bat again.
  echo.
)

rem ---- 3. Virtual environment + packages ----
if not exist ".venv\Scripts\python.exe" (
  echo  Creating Python virtual environment...
  %PYEXE% -m venv .venv || goto :fail
)
echo  Installing Python packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip -q
".venv\Scripts\python.exe" -m pip install -r backend\requirements.txt -q || goto :fail

rem ---- 4. Run every step and the checklist ----
".venv\Scripts\python.exe" scripts\checklist.py
set "RC=%ERRORLEVEL%"
echo.
if "%RC%"=="0" (echo  ALL CHECKS PASSED.) else (echo  SOME CHECKS FAILED - see reports\CHECKLIST.md and reports\lab_run.log)

rem ---- 5. First-time git commit (optional) ----
where git >nul 2>&1 && if not exist ".git" (
  git init -b main >nul 2>&1
  git add -A >nul 2>&1
  git commit -q -m "Initial build of Ocho Rios AI Workbench" >nul 2>&1 && echo  Created local git repository with first commit.
)
echo  To publish to GitHub later, run scripts\publish_to_github.bat
echo.

rem ---- 6. Launch the apps ----
choice /C YN /M " Open the workbench in your browser now"
if errorlevel 2 goto :done
echo.
echo  Starting API on http://127.0.0.1:8000  (close this window or press Ctrl+C to stop)
start "" /b powershell -NoProfile -Command "Start-Sleep -Seconds 4; Start-Process 'http://127.0.0.1:8000/app/'"
cd backend
"..\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
goto :done

:nopython
echo  [ERROR] Python 3.10 or newer is required.
echo          Install from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
goto :done

:fail
echo  [ERROR] Setup failed. See the messages above.

:done
echo.
pause
endlocal
