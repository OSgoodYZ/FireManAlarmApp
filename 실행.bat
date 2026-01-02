@echo off
echo ================================
echo Fire Inspection Management System
echo ================================
echo.
echo Starting application...
python main_simple.py
if errorlevel 1 (
    echo.
    echo Error occurred. Press any key to exit.
    pause >nul
)