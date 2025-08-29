@echo off
REM Launch backend and frontend for the project in two separate windows
REM Prerequisites: .venv created and dependencies installed; GEMINI_API_KEY set in environment or .env

setlocal ENABLEDELAYEDEXPANSION

REM Move to project root
cd /d %~dp0

REM Detect venv python
set VENV_PY=d:\Price_Prediction\.venv\Scripts\python.exe
if not exist "%VENV_PY%" (
  echo [WARN] Virtual environment Python not found at %VENV_PY%
  echo        Falling back to system Python.
  set VENV_PY=python
)

REM Backend command
set BACKEND_CMD=%VENV_PY% -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

REM Frontend command
set FRONTEND_CMD=d:\Price_Prediction\.venv\Scripts\streamlit.exe run d:\Price_Prediction\frontend\app.py
if not exist d:\Price_Prediction\.venv\Scripts\streamlit.exe (
  set FRONTEND_CMD=streamlit run d:\Price_Prediction\frontend\app.py
)

REM Start backend in a new window
start "Auction Backend" cmd /k "%BACKEND_CMD%"

REM Small delay to allow backend to start
ping -n 3 127.0.0.1 > nul

REM Start frontend in a new window
start "Auction Frontend" cmd /k "%FRONTEND_CMD%"

echo Both backend and frontend have been launched in separate windows.
endlocal
pause