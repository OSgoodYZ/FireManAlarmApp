# 소방 점검 관리 시스템 - EXE 실행 가이드

## EXE 파일 생성 완료!

### 1. EXE 파일 위치
```
dist\FireInspectionManager.exe
```

### 2. 실행 방법

#### 방법 1: 직접 실행
1. `dist` 폴더로 이동
2. `FireInspectionManager.exe` 더블클릭

#### 방법 2: 배치 파일로 실행
```batch
실행_exe.bat
```

### 3. 필수 파일 구조
```
dist\
├── FireInspectionManager.exe    # 실행 파일
└── data\
    └── templates\               # Excel 템플릿 파일들
        ├── 건물정보_한글샘플.xlsx
        ├── building_data_sample.xlsx
        └── ...
```

### 4. 주의사항

- **첫 실행 시**: 샘플 데이터 가져오기 메시지가 나타납니다
- **데이터베이스**: `data\fireman.db` 파일이 자동 생성됩니다
- **템플릿 파일**: `data\templates` 폴더가 exe 파일과 같은 위치에 있어야 합니다

### 5. 배포 방법

다른 컴퓨터에서 사용하려면:

1. `dist` 폴더 전체를 복사
2. 또는 다음 파일들만 복사:
   - `FireInspectionManager.exe`
   - `data` 폴더 (templates 포함)

### 6. 문제 해결

#### Windows Defender 경고가 나타날 때
- "추가 정보" 클릭
- "실행" 선택

#### 실행이 안 될 때
- Windows 10 이상 필요
- 관리자 권한으로 실행 시도

### 7. EXE 재빌드 방법

코드를 수정한 후 다시 빌드하려면:
```batch
build.bat
```

또는 Python에서:
```bash
python build_exe.py
```

---

## 기능 요약

- **건물 관리**: 소방 점검 대상 건물 등록/수정/삭제
- **일정 자동 생성**: 건축사용승인일 기준 연간 점검 일정 자동 계산
- **D-Day 알림**: 제출 마감일 자동 알림 (D-10, D-5, D-3, D-1)
- **Excel 연동**: 대량 데이터 가져오기/내보내기
- **대시보드**: 월별 점검 현황 한눈에 보기

---

생성일: 2026-01-02