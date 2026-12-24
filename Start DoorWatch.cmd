@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto check
echo Preparing DoorWatch for first use...
py -3 -c "import tkinter, venv" >nul 2>&1
if errorlevel 1 goto fallback
py -3 -m venv .venv
if errorlevel 1 goto failed
goto check

:fallback
python -c "import tkinter, venv" >nul 2>&1
if errorlevel 1 goto failed
python -m venv .venv
if errorlevel 1 goto failed

:check
"%PY%" -c "import tkinter, serial; assert serial.VERSION == '3.5'" >nul 2>&1
if not errorlevel 1 goto launch
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto failed

:launch
start "" ".venv\Scripts\pythonw.exe" "doorwatch.py"
exit /b 0

:failed
echo DoorWatch could not start. Check Python 3, Tkinter and internet access.
echo See README.md for setup and repair steps.
pause
exit /b 1
