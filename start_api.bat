@echo off
cd /d %~dp0
set PYTHONPATH=.
echo Starting NarxBot API on port 8888...
python -m uvicorn api.main:app --host 0.0.0.0 --port 8888 --reload
pause
