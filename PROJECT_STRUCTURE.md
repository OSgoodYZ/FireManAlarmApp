# 🔥 소방 점검 관리 시스템 - 프로젝트 구조

## 📁 최종 파일 구조

```
fireMan/
│
├── 📄 main.py                    # 전체 기능 메인 애플리케이션
├── 📄 main_simple.py              # 간소화 버전 (테스트/실행용)
├── 📄 requirements.txt            # Python 패키지 의존성
├── 📄 README.md                   # 프로젝트 소개 (영문)
├── 📄 사용설명서.md               # 한글 사용 설명서
├── 📄 설계 지침.md                # 원본 설계 문서
├── 📄 PROJECT_STRUCTURE.md        # 이 문서 (프로젝트 구조 설명)
│
├── 🦇 실행.bat                   # 프로그램 실행 배치 파일
├── 🦇 run.bat                    # 대체 실행 파일
├── 📄 test_simple.py              # 컴포넌트 테스트
├── 📄 create_sample_excel.py      # Excel 샘플 생성 스크립트
│
├── 📁 models/                     # 데이터베이스 모델
│   └── 📄 database.py            # SQLite DB 스키마 (Building, Inspection, Notification)
│
├── 📁 services/                   # 비즈니스 로직 서비스
│   ├── 📄 scheduler.py           # 점검 일정 계산/관리
│   ├── 📄 notifier.py            # D-Day 알림 서비스
│   ├── 📄 excel_import.py        # Excel 파일 가져오기
│   └── 📄 excel_template_creator.py # Excel 템플릿 생성
│
├── 📁 ui/                         # 사용자 인터페이스 (PyQt6)
│   ├── 📄 main_window.py         # 메인 윈도우
│   ├── 📄 dashboard.py           # 대시보드 위젯
│   └── 📄 building_manager.py    # 건물 관리 위젯
│
└── 📁 data/                       # 데이터 파일
    └── 📁 templates/              # Excel 템플릿
        ├── 📊 건물정보_한글샘플.xlsx    # ✅ 한글 샘플 데이터 (20개 건물)
        ├── 📊 building_data_sample.xlsx # 메인 샘플 파일
        ├── 📊 건물정보_기본템플릿.xlsx  # 빈 템플릿
        ├── 📊 건물정보_샘플데이터.xlsx  # 구 버전 샘플
        ├── 📄 건물정보_구글시트용.csv   # 구글 시트용 CSV
        └── 📄 구글시트_사용방법.md      # 구글 시트 사용 가이드
```

## 🗑️ 삭제된 파일들

- ❌ `nul` - 실수로 생성된 파일
- ❌ `test_excel.py` - 임시 테스트 파일
- ❌ `create_korean_sample_excel.py` - 샘플 생성 후 불필요
- ❌ `services/excel_import_fixed.py` - 수정 테스트용 중복 파일
- ❌ `data/test*.db` - 테스트 데이터베이스 파일들
- ❌ `data/templates/test*.xlsx` - 테스트 Excel 파일들
- ❌ `fireMan/` - 중복 디렉토리
- ❌ `__pycache__/` - Python 캐시 파일들

## 🚀 실행 방법

### 방법 1: 배치 파일 실행
```bash
실행.bat
```

### 방법 2: Python 직접 실행
```bash
python main_simple.py
```

### 방법 3: 전체 기능 실행
```bash
python main.py
```

## 📊 사용 가능한 데이터 파일

### Excel 템플릿 (우선순위)
1. **건물정보_한글샘플.xlsx** - 한글 건물명, 20개 샘플 (추천)
2. **building_data_sample.xlsx** - 기본 샘플
3. **건물정보_기본템플릿.xlsx** - 빈 템플릿 (새 데이터 입력용)

### 구글 시트용
- **건물정보_구글시트용.csv** - 구글 시트 가져오기용
- **구글시트_사용방법.md** - 사용 가이드

## 💡 핵심 기능

1. **건물 관리** - 점검 대상 건물 데이터베이스
2. **자동 일정 생성** - 건축사용승인일 기준 점검 일정
3. **D-Day 알림** - D-10, D-5, D-3, D-1 자동 알림
4. **월별 대시보드** - 점검 현황 한눈에 보기
5. **Excel 가져오기/내보내기** - 대량 데이터 처리

## 📝 참고사항

- SQLite 데이터베이스는 `data/fireman.db`에 자동 생성
- 첫 실행 시 샘플 데이터 가져오기 선택 가능
- 모든 날짜는 YYYY-MM-DD 형식
- 전화번호는 하이픈 포함 (010-0000-0000)