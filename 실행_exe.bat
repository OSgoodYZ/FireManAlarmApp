@echo off
echo ================================
echo Fire Inspection Manager
echo ================================
echo.

if exist "dist\FireInspectionManager.exe" (
    echo Starting application...
    start "" "dist\FireInspectionManager.exe"
) else (
    echo [ERROR] EXE file not found!
    echo.
    echo Please build the EXE first by running:
    echo   build.bat
    echo.
    pause
)