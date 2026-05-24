@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================
echo   WinAi Skills Web Service
echo ========================================
echo.
echo Starting web service...
echo.
py -X utf8 app.py
pause
