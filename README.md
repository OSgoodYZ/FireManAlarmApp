# 🔥 소방 점검 관리 시스템 (Fire Inspection Management System)

건물의 소방 점검 일정을 체계적으로 관리하고 제출 마감일을 추적하는 데스크톱 애플리케이션

## ✨ 주요 기능

### 📊 대시보드
- 이번 달 점검 대상 건물 한눈에 보기
- 점검 상태별 통계 (예정/완료/초과)
- D-Day 카운트다운 표시
- 월간 진행률 확인

### 🏢 건물 관리
- 건물 정보 CRUD (생성/조회/수정/삭제)
- Excel 파일 일괄 가져오기
- 건축사용승인일 기준 자동 점검 일정 생성

### 📅 점검 일정 관리
- 작동기능점검 (연 2회) 자동 생성
- 종합정밀점검 (연 1회) 자동 생성
- 점검 완료 후 7일 제출 기한 추적
- 상태 관리 (예정→점검완료→제출완료)

### 🔔 D-Day 알림 시스템
- 제출 마감 D-10, D-5, D-3, D-1 자동 알림
- Windows 데스크톱 알림 지원
- 일일 요약 알림

## 🚀 빠른 시작

### 실행 파일 사용 (일반 사용자)
1. `FireMan.exe` 다운로드
2. 더블클릭하여 실행

### Python으로 실행 (개발자)
```bash
# 저장소 클론
git clone https://github.com/yourusername/fireMan.git
cd fireMan

# 의존성 설치
pip install -r requirements.txt

# 실행
python main.py
```

## 📁 프로젝트 구조

```
fireMan/
├── main.py                 # 메인 실행 파일
├── requirements.txt        # Python 패키지 목록
├── 사용설명서.md           # 한글 사용 설명서
├── ui/                     # GUI 인터페이스
│   ├── main_window.py      # 메인 윈도우
│   ├── dashboard.py        # 대시보드 위젯
│   └── building_manager.py # 건물 관리 위젯
├── models/                 # 데이터 모델
│   └── database.py         # SQLite 데이터베이스
├── services/               # 비즈니스 로직
│   ├── scheduler.py        # 점검 일정 계산
│   ├── notifier.py         # 알림 서비스
│   ├── excel_import.py     # Excel 가져오기
│   └── excel_template_creator.py # 템플릿 생성
├── data/                   # 데이터 파일
│   ├── fireman.db          # SQLite 데이터베이스
│   └── templates/          # Excel 템플릿
│       ├── 건물정보_기본템플릿.xlsx
│       └── 건물정보_샘플데이터.xlsx
└── docs/                   # 문서
```

## 📋 시스템 요구사항

- **OS**: Windows 10 이상
- **Python**: 3.10+ (소스 실행 시)
- **저장공간**: 200MB 이상
- **메모리**: 2GB RAM 이상

## 🛠️ 기술 스택

- **GUI Framework**: PyQt6
- **Database**: SQLite
- **Excel Processing**: openpyxl
- **Notifications**: plyer
- **Scheduling**: APScheduler

## 📊 Excel 데이터 형식

Excel 파일은 다음 컬럼을 포함해야 합니다:

| 컬럼명 | 타입 | 필수 | 예시 |
|--------|------|------|------|
| 건물명 | 문자열 | ✅ | 아산시청 본관 |
| 건물주소 | 문자열 | ✅ | 충청남도 아산시 번영로 224 |
| 건축물용도 | 문자열 | ✅ | 업무시설 |
| 건축사용승인일 | 날짜 | ✅ | 2020-03-15 |
| 연면적(m²) | 숫자 | ✅ | 1234.56 |
| 관계인명 | 문자열 | ✅ | 홍길동 |
| 관계인연락처 | 문자열 | ✅ | 010-1234-5678 |
| 관계인이메일 | 문자열 | ⬜ | hong@example.com |

## 🏗️ 빌드 방법

실행 파일(.exe) 생성:

```bash
# PyInstaller 설치
pip install pyinstaller

# 실행 파일 빌드
pyinstaller --onefile --windowed --name="FireMan" --icon="icon.ico" main.py
```

## 📝 라이선스

이 프로젝트는 소방 점검 관리 목적으로 개발되었습니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 지원

문제가 발생하면 Issues 섹션에 등록해주세요.

## 🙏 감사의 글

이 프로그램은 소방 안전 관리자들의 업무 효율성 향상을 위해 개발되었습니다.

---

**Version**: 1.0.0
**Last Updated**: 2024-01-02