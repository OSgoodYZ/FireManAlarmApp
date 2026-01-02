"""
Main Window for Fire Inspection Management System
소방 점검 관리 시스템 메인 윈도우
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton, QLabel,
    QGroupBox, QMessageBox, QFileDialog, QHeaderView,
    QTabWidget, QComboBox, QDateEdit, QTextEdit,
    QGridLayout, QSplitter
)
from PyQt6.QtCore import Qt, QDate, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QIcon, QAction
from datetime import date, datetime
from ui.dashboard import DashboardWidget
from ui.building_manager import BuildingManagerWidget
from services.excel_import import ExcelImporter
from services.notifier import NotificationService
import sys

class MainWindow(QMainWindow):
    """메인 윈도우 클래스"""

    def __init__(self, db_manager, scheduler):
        super().__init__()
        self.db = db_manager
        self.scheduler = scheduler
        self.notifier = NotificationService(self.db)

        self.setWindowTitle("🔥 소방 점검 관리 시스템")
        self.setGeometry(100, 100, 1400, 800)

        # Set up UI
        self.setup_ui()

        # Start notification timer
        self.setup_notification_timer()

    def setup_ui(self):
        """UI 초기 설정"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout(central_widget)

        # Menu bar
        self.create_menu_bar()

        # Title and controls
        self.create_header()
        main_layout.addWidget(self.header_widget)

        # Tab widget for different views
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)

        # Dashboard tab
        self.dashboard = DashboardWidget(self.db, self.scheduler)
        self.tab_widget.addTab(self.dashboard, "📊 대시보드")

        # Building management tab
        self.building_manager = BuildingManagerWidget(self.db, self.scheduler)
        self.tab_widget.addTab(self.building_manager, "🏢 건물 관리")

        # Inspection management tab
        self.inspection_widget = self.create_inspection_tab()
        self.tab_widget.addTab(self.inspection_widget, "📋 점검 관리")

        # Status bar
        self.status_bar = self.statusBar()
        self.update_status_bar()

    def create_menu_bar(self):
        """메뉴바 생성"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu('파일')

        import_action = QAction('Excel 가져오기', self)
        import_action.triggered.connect(self.import_excel)
        file_menu.addAction(import_action)

        export_action = QAction('데이터 내보내기', self)
        export_action.triggered.connect(self.export_data)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        exit_action = QAction('종료', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View menu
        view_menu = menubar.addMenu('보기')

        refresh_action = QAction('새로고침', self)
        refresh_action.triggered.connect(self.refresh_all)
        view_menu.addAction(refresh_action)

        # Help menu
        help_menu = menubar.addMenu('도움말')

        about_action = QAction('프로그램 정보', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def create_header(self):
        """헤더 영역 생성"""
        self.header_widget = QWidget()
        header_layout = QHBoxLayout(self.header_widget)

        # Title
        title_label = QLabel("소방 점검 관리 시스템")
        title_font = QFont("맑은 고딕", 16, QFont.Weight.Bold)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        # Current date
        today_label = QLabel(f"오늘: {date.today().strftime('%Y년 %m월 %d일')}")
        today_label.setFont(QFont("맑은 고딕", 10))
        header_layout.addWidget(today_label)

        # Import button
        import_btn = QPushButton("📁 Excel 가져오기")
        import_btn.clicked.connect(self.import_excel)
        header_layout.addWidget(import_btn)

        # Refresh button
        refresh_btn = QPushButton("🔄 새로고침")
        refresh_btn.clicked.connect(self.refresh_all)
        header_layout.addWidget(refresh_btn)

    def create_inspection_tab(self):
        """점검 관리 탭 생성"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Controls
        controls_layout = QHBoxLayout()

        # Year selector
        controls_layout.addWidget(QLabel("연도:"))
        self.year_combo = QComboBox()
        current_year = date.today().year
        for year in range(current_year - 2, current_year + 3):
            self.year_combo.addItem(str(year))
        self.year_combo.setCurrentText(str(current_year))
        self.year_combo.currentTextChanged.connect(self.load_inspections)
        controls_layout.addWidget(self.year_combo)

        # Month selector
        controls_layout.addWidget(QLabel("월:"))
        self.month_combo = QComboBox()
        for month in range(1, 13):
            self.month_combo.addItem(f"{month}월")
        self.month_combo.setCurrentIndex(date.today().month - 1)
        self.month_combo.currentIndexChanged.connect(self.load_inspections)
        controls_layout.addWidget(self.month_combo)

        controls_layout.addStretch()

        # Generate inspections button
        generate_btn = QPushButton("연간 점검 일정 생성")
        generate_btn.clicked.connect(self.generate_annual_inspections)
        controls_layout.addWidget(generate_btn)

        layout.addLayout(controls_layout)

        # Inspection table
        self.inspection_table = QTableWidget()
        self.inspection_table.setColumnCount(9)
        self.inspection_table.setHorizontalHeaderLabels([
            "건물명", "주소", "점검유형", "예정일", "실제점검일",
            "제출마감", "상태", "D-Day", "작업"
        ])
        self.inspection_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.inspection_table)

        # Load initial data
        self.load_inspections()

        return widget

    def import_excel(self):
        """Excel 파일 가져오기"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Excel 파일 선택",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if file_path:
            try:
                importer = ExcelImporter(self.db)
                result = importer.import_from_excel(file_path)

                # Generate inspections for imported buildings
                current_year = date.today().year
                for building_id in result['building_ids']:
                    self.scheduler.generate_annual_inspections(building_id, current_year)

                QMessageBox.information(
                    self,
                    "가져오기 완료",
                    f"성공: {result['success']}건\n"
                    f"실패: {result['failed']}건\n"
                    f"중복: {result['duplicates']}건"
                )
                self.refresh_all()

            except Exception as e:
                QMessageBox.critical(
                    self,
                    "가져오기 오류",
                    f"Excel 파일을 가져오는 중 오류가 발생했습니다:\n{str(e)}"
                )

    def export_data(self):
        """데이터 내보내기"""
        # TODO: Implement export functionality
        QMessageBox.information(self, "알림", "데이터 내보내기 기능은 개발 중입니다.")

    def refresh_all(self):
        """모든 데이터 새로고침"""
        self.dashboard.refresh_data()
        self.building_manager.load_buildings()
        self.load_inspections()
        self.update_status_bar()

    def load_inspections(self):
        """점검 일정 로드"""
        year = int(self.year_combo.currentText())
        month = self.month_combo.currentIndex() + 1

        inspections = self.scheduler.get_monthly_inspections(year, month)

        self.inspection_table.setRowCount(len(inspections))

        for row, data in enumerate(inspections):
            inspection = data['inspection']
            building = data['building']

            # Building info
            self.inspection_table.setItem(row, 0, QTableWidgetItem(building.name))
            self.inspection_table.setItem(row, 1, QTableWidgetItem(building.address))

            # Inspection info
            self.inspection_table.setItem(row, 2, QTableWidgetItem(data['type_korean']))

            if inspection.scheduled_date:
                self.inspection_table.setItem(row, 3, QTableWidgetItem(
                    inspection.scheduled_date.strftime('%Y-%m-%d')
                ))

            if inspection.actual_date:
                self.inspection_table.setItem(row, 4, QTableWidgetItem(
                    inspection.actual_date.strftime('%Y-%m-%d')
                ))

            if inspection.submission_deadline:
                self.inspection_table.setItem(row, 5, QTableWidgetItem(
                    inspection.submission_deadline.strftime('%Y-%m-%d')
                ))

            # Status
            status_item = QTableWidgetItem(self.get_status_korean(inspection.status))
            status_item.setBackground(self.get_status_color(inspection.status))
            self.inspection_table.setItem(row, 6, status_item)

            # D-Day
            d_day_item = QTableWidgetItem(str(data['d_day']))
            if 'D-' in str(data['d_day']):
                days = int(str(data['d_day']).replace('D-', ''))
                if days <= 3:
                    d_day_item.setBackground(QColor(255, 200, 200))
                elif days <= 7:
                    d_day_item.setBackground(QColor(255, 255, 200))
            elif '초과' in str(data['d_day']):
                d_day_item.setBackground(QColor(255, 150, 150))
            self.inspection_table.setItem(row, 7, d_day_item)

            # Action buttons
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5, 2, 5, 2)

            if inspection.status == 'pending':
                complete_btn = QPushButton("점검완료")
                complete_btn.clicked.connect(lambda checked, i=inspection.id: self.complete_inspection(i))
                action_layout.addWidget(complete_btn)
            elif inspection.status == 'inspected':
                submit_btn = QPushButton("제출완료")
                submit_btn.clicked.connect(lambda checked, i=inspection.id: self.submit_inspection(i))
                action_layout.addWidget(submit_btn)

            self.inspection_table.setCellWidget(row, 8, action_widget)

    def complete_inspection(self, inspection_id):
        """점검 완료 처리"""
        self.scheduler.update_inspection_completed(inspection_id, date.today())
        QMessageBox.information(self, "완료", "점검이 완료 처리되었습니다.")
        self.load_inspections()

    def submit_inspection(self, inspection_id):
        """제출 완료 처리"""
        self.scheduler.mark_inspection_submitted(inspection_id, date.today())
        QMessageBox.information(self, "완료", "보고서 제출이 완료 처리되었습니다.")
        self.load_inspections()

    def generate_annual_inspections(self):
        """연간 점검 일정 생성"""
        year = int(self.year_combo.currentText())
        inspections = self.scheduler.generate_all_building_inspections(year)

        QMessageBox.information(
            self,
            "생성 완료",
            f"{year}년 점검 일정이 생성되었습니다.\n"
            f"총 {len(inspections)}건의 점검이 생성되었습니다."
        )
        self.load_inspections()

    def get_status_korean(self, status):
        """상태를 한글로 변환"""
        status_map = {
            'pending': '점검예정',
            'inspected': '점검완료',
            'submitted': '제출완료',
            'overdue': '기한초과'
        }
        return status_map.get(status, status)

    def get_status_color(self, status):
        """상태별 색상 반환"""
        colors = {
            'pending': QColor(240, 240, 240),
            'inspected': QColor(255, 255, 200),
            'submitted': QColor(200, 255, 200),
            'overdue': QColor(255, 200, 200)
        }
        return colors.get(status, QColor(255, 255, 255))

    def setup_notification_timer(self):
        """알림 타이머 설정"""
        self.notification_timer = QTimer()
        self.notification_timer.timeout.connect(self.check_notifications)
        self.notification_timer.start(60000)  # Check every minute

    def check_notifications(self):
        """알림 확인 및 전송"""
        self.notifier.check_and_send_notifications()

    def update_status_bar(self):
        """상태바 업데이트"""
        buildings_count = len(self.db.get_all_buildings())
        pending_count = len(self.db.get_pending_inspections())
        self.status_bar.showMessage(
            f"등록 건물: {buildings_count}개 | 대기중인 점검: {pending_count}건"
        )

    def show_about(self):
        """프로그램 정보 표시"""
        QMessageBox.about(
            self,
            "프로그램 정보",
            "소방 점검 관리 시스템 v1.0\n\n"
            "이 프로그램은 건물의 소방 점검 일정을 관리하고\n"
            "제출 마감일을 추적하는 시스템입니다.\n\n"
            "© 2024 Fire Inspection Manager"
        )

    def closeEvent(self, event):
        """프로그램 종료 시"""
        reply = QMessageBox.question(
            self,
            '종료 확인',
            '프로그램을 종료하시겠습니까?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.db.close()
            event.accept()
        else:
            event.ignore()