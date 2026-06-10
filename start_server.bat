@echo off
echo Starting Eduly Server...
echo.
cd /d "d:\chatbox"
echo Current directory: %CD%
echo.
python backend\app.py
echo.
echo Server stopped. Press any key to exit.
pause