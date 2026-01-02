@echo off
echo ========================================
echo Fire Inspection Manager - EXE Builder
echo ========================================
echo.

REM Python과 PyInstaller 확인
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10 or higher
    pause
    exit /b 1
)

echo [1/3] Installing PyInstaller if needed...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
) else (
    echo PyInstaller is already installed.
)

echo.
echo [2/3] Building EXE file...
echo This may take a few minutes...
echo.

REM spec 파일을 사용하여 빌드
if exist FireInspectionManager.spec (
    pyinstaller FireInspectionManager.spec --clean --noconfirm
) else (
    REM spec 파일이 없으면 직접 빌드
    pyinstaller main_simple.py ^
        --name FireInspectionManager ^
        --onefile ^
        --windowed ^
        --add-data "data/templates;data/templates" ^
        --hidden-import PyQt6 ^
        --hidden-import sqlalchemy ^
        --hidden-import pandas ^
        --hidden-import openpyxl ^
        --hidden-import plyer ^
        --clean ^
        --noconfirm
)

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed!
    pause
    exit /b 1
)

echo.
echo [3/3] Copying data files...

REM data/templates 폴더 복사
if not exist "dist\data" mkdir "dist\data"
xcopy /E /I /Y "data\templates" "dist\data\templates" >nul 2>&1

echo.
echo ========================================
echo BUILD SUCCESSFUL!
echo ========================================
echo.
echo EXE file created: dist\FireInspectionManager.exe
echo.
echo You can now run the program by double-clicking:
echo   dist\FireInspectionManager.exe
echo.
pause