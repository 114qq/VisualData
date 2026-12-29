@echo off
cd /d "%~dp0"
python -B preview.py
if errorlevel 1 pause
