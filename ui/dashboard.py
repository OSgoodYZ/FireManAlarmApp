"""
Dashboard Widget for Fire Inspection Management System
대시보드 위젯
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QGroupBox, QTableWidget, QTableWidgetItem,
    QProgressBar, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from datetime import date, datetime

class StatCard(QGroupBox):
    """통계 카드 위젯"""

    def __init__(self, title, value, color="#2F75B5"):
        super().__init__()
        self.setTitle(title)
        self.setStyleSheet(f"""
            QGroupBox {{
                font-weight: bold;
                border: 2px solid {color};
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }}
        """)

        layout = QVBoxLayout()

        self.value_label = QLabel(str(value))
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont("맑은 고딕", 24, QFont.Weight.Bold)
        self.value_label.setFont(font)
        layout.addWidget(self.value_label)

        self.setLayout(layout)

    def update_value(self, value):
        """값 업데이트"""
        self.value_label.setText(str(value))

class DashboardWidget(QWidget):
    """대시보드 위젯"""

    def __init__(self, db_manager, scheduler):
        super().__init__()
        self.db = db_manager
        self.scheduler = scheduler
        self.setup_ui()
        self.refresh_data()

    def setup_ui(self):
        """UI 설정"""
        layout = QVBoxLayout(self)

        # Title
        title_label = QLabel("이번 달 점검 현황")
        title_label.setFont(QFont("맑은 고딕", 14, QFont.Weight.Bold))
        layout.addWidget(title_label)

        # Stats cards
        stats_layout = QHBoxLayout()

        self.total_card = StatCard("전체 건물", "0", "#2F75B5")
        stats_layout.addWidget(self.total_card)

        self.pending_card = StatCard("점검 예정", "0", "#FFA500")
        stats_layout.addWidget(self.pending_card)

        self.completed_card = StatCard("점검 완료", "0", "#32CD32")
        stats_layout.addWidget(self.completed_card)

        self.overdue_card = StatCard("기한 초과", "0", "#FF6347")
        stats_layout.addWidget(self.overdue_card)

        layout.addLayout(stats_layout)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(separator)

        # Current month inspections
        month_label = QLabel(f"{date.today().year}년 {date.today().month}월 점검 대상")
        month_label.setFont(QFont("맑은 고딕", 12, QFont.Weight.Bold))
        layout.addWidget(month_label)

        # Inspection list table
        self.inspection_table = QTableWidget()
        self.inspection_table.setColumnCount(6)
        self.inspection_table.setHorizontalHeaderLabels([
            "건물명", "점검유형", "예정일", "상태", "D-Day", "관계인"
        ])
        self.inspection_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.inspection_table)

        # Progress section
        progress_group = QGroupBox("월간 진행률")
        progress_layout = QVBoxLayout()

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)

        self.progress_label = QLabel("0 / 0 완료")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.progress_label)

        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)

    def refresh_data(self):
        """데이터 새로고침"""
        # Get current month inspections
        current_year = date.today().year
        current_month = date.today().month

        monthly_inspections = self.scheduler.get_monthly_inspections(current_year, current_month)

        # Update stats
        total = len(monthly_inspections)
        pending = sum(1 for i in monthly_inspections if i['inspection'].status == 'pending')
        completed = sum(1 for i in monthly_inspections if i['inspection'].status == 'submitted')
        overdue = len(self.scheduler.get_overdue_inspections())

        self.total_card.update_value(total)
        self.pending_card.update_value(pending)
        self.completed_card.update_value(completed)
        self.overdue_card.update_value(overdue)

        # Update table
        self.inspection_table.setRowCount(len(monthly_inspections))

        for row, data in enumerate(monthly_inspections):
            inspection = data['inspection']
            building = data['building']

            # Building name
            self.inspection_table.setItem(row, 0, QTableWidgetItem(building.name))

            # Inspection type
            self.inspection_table.setItem(row, 1, QTableWidgetItem(data['type_korean']))

            # Scheduled date
            if inspection.scheduled_date:
                date_item = QTableWidgetItem(inspection.scheduled_date.strftime('%m/%d'))
                self.inspection_table.setItem(row, 2, date_item)

            # Status
            status_text = self.get_status_korean(inspection.status)
            status_item = QTableWidgetItem(status_text)
            status_item.setBackground(self.get_status_color(inspection.status))
            self.inspection_table.setItem(row, 3, status_item)

            # D-Day
            d_day_text = str(data['d_day'])
            d_day_item = QTableWidgetItem(d_day_text)

            if 'D-' in d_day_text:
                try:
                    days = int(d_day_text.replace('D-', ''))
                    if days <= 3:
                        d_day_item.setBackground(QColor(255, 200, 200))
                        d_day_item.setForeground(QColor(200, 0, 0))
                    elif days <= 7:
                        d_day_item.setBackground(QColor(255, 255, 200))
                except:
                    pass
            elif '초과' in d_day_text:
                d_day_item.setBackground(QColor(255, 150, 150))
                d_day_item.setForeground(QColor(150, 0, 0))
            elif '완료' in d_day_text:
                d_day_item.setBackground(QColor(200, 255, 200))

            self.inspection_table.setItem(row, 4, d_day_item)

            # Manager
            self.inspection_table.setItem(row, 5, QTableWidgetItem(
                f"{building.manager_name} ({building.manager_phone})"
            ))

        # Update progress
        if total > 0:
            progress = int((completed / total) * 100)
            self.progress_bar.setValue(progress)
            self.progress_label.setText(f"{completed} / {total} 완료")
        else:
            self.progress_bar.setValue(0)
            self.progress_label.setText("0 / 0 완료")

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