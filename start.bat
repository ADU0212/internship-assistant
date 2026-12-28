@echo off
title Internship Assistant
cd /d "%~dp0"
set "VENV=%LOCALAPPDATA%\InternshipAssistant\venv"
set "PY=%VENV%\Scripts\python.exe"
if exist "%VENV%\ready.txt" goto run

echo First start: setting things up. This takes a few minutes.
py -3 -m venv "%VENV%" 2>nul
if not exist "%PY%" python -m venv "%VENV%"
if not exist "%PY%" goto nopython
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo ready> "%VENV%\ready.txt"

:run
echo.
echo The page opens in your browser in a few seconds.
echo Keep this window open. Close it when you are finished.
echo.
start "" /min cmd /c "timeout /t 5 /nobreak >nul & start http://localhost:8000"
"%PY%" -m uvicorn assistant.main:app --port 8000
echo.
echo The assistant has stopped.
pause
exit /b

:nopython
echo Python was not found. Install it from https://www.python.org/downloads/
echo and tick "Add python.exe to PATH". Then open this file again.
pause
exit /b 1

:failed
echo The setup did not finish. Check your internet and open this file again.
pause
exit /b 1
