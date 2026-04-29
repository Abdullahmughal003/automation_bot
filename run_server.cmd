@echo off
cd /d "%~dp0"
set PYTHONPATH=%~dp0
call "%~dp0venv\Scripts\activate.bat"
echo Starting FastAPI at http://127.0.0.1:8000/
echo Leave this window open. Press Ctrl+C to stop.
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
pause
