@echo off
cd /d %~dp0
set PYTHONPATH=.
echo Starting NarxBot Telegram Bot...
python -m bot.main
pause
