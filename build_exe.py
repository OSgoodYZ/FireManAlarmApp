"""
Build EXE file using PyInstaller
EXE 파일 빌드 스크립트
"""

import PyInstaller.__main__
import os
import shutil
from pathlib import Path

def clean_build_dirs():
    """빌드 디렉토리 정리"""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"Cleaned: {dir_name}")

    # .spec 파일 삭제
    for spec_file in Path('.').glob('*.spec'):
        spec_file.unlink()
        print(f"Deleted: {spec_file}")

def build_exe():
    """EXE 파일 빌드"""

    # 빌드 전 정리
    clean_build_dirs()

    # PyInstaller 옵션
    options = [
        'main_simple.py',  # 메인 파일
        '--name=FireInspectionManager',  # EXE 파일명
        '--onefile',  # 단일 파일로 생성
        '--windowed',  # 콘솔 창 숨김
        '--icon=NONE',  # 아이콘 (없으면 기본값)
        '--add-data=data/templates;data/templates',  # 템플릿 파일 포함
        '--add-data=models;models',  # models 디렉토리
        '--add-data=services;services',  # services 디렉토리
        '--add-data=ui;ui',  # ui 디렉토리
        '--hidden-import=PyQt6',
        '--hidden-import=PyQt6.QtCore',
        '--hidden-import=PyQt6.QtGui',
        '--hidden-import=PyQt6.QtWidgets',
        '--hidden-import=sqlalchemy',
        '--hidden-import=pandas',
        '--hidden-import=openpyxl',
        '--hidden-import=plyer',
        '--hidden-import=apscheduler',
        '--hidden-import=dateutil',
        '--clean',  # 임시 파일 정리
        '--noconfirm',  # 확인 없이 진행
    ]

    print("Building EXE file...")
    print("Options:", ' '.join(options))

    try:
        PyInstaller.__main__.run(options)
        print("\n✅ Build completed successfully!")
        print(f"EXE file location: dist/FireInspectionManager.exe")

        # data 폴더 복사 (템플릿 파일들)
        if os.path.exists('dist'):
            dist_data_path = 'dist/data'
            if not os.path.exists(dist_data_path):
                os.makedirs(dist_data_path)

            # templates 폴더 복사
            if os.path.exists('data/templates'):
                shutil.copytree('data/templates', 'dist/data/templates', dirs_exist_ok=True)
                print("✅ Copied template files to dist/data/templates")

    except Exception as e:
        print(f"\n❌ Build failed: {e}")
        return False

    return True

if __name__ == "__main__":
    if build_exe():
        print("\n" + "="*50)
        print("Build completed!")
        print("You can find the EXE file in the 'dist' folder")
        print("="*50)
    else:
        print("\nBuild failed. Please check the errors above.")