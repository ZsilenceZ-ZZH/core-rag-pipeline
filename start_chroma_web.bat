@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================
echo  ChromaDB Web UI
echo ================================
echo.

start /B "" "venv\Scripts\chroma.exe" run --path "data\chroma_db" >nul 2>&1
ping -n 6 127.0.0.1 >nul

start /B "" "venv\Scripts\python.exe" "web_ui.py"
ping -n 3 127.0.0.1 >nul

start http://127.0.0.1:9000

echo Browser opened at http://127.0.0.1:9000
echo Close this window to stop all services
echo.
pause >nul
taskkill /F /IM chroma.exe >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq web_ui.py" >nul 2>&1
