@echo off
title Nexus Portable
set BASE=%~dp0..
set OLLAMA_MODELS=%BASE%models
set OLLAMA_HOST=127.0.0.1:11434
echo Starting Ollama...
start /B "" "%BASE%bin\win\ollama.exe" serve >nul 2>&1
timeout /t 4 /nobreak >nul
cd /d "%BASE%portable"
"%BASE%python_win\python.exe" main.py
taskkill /F /IM ollama.exe >nul 2>&1
echo Done.
pause
