"""
Building Manager Widget for Fire Inspection Management System
건물 관리 위젯
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QLineEdit, QDateEdit, QComboBox, QDialogButtonBox,
    QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import date

class BuildingDialog(QDialog):
    """건물 정보 입력/수정 다이얼로그"""

    def __init__(self, parent=None, building=None):
        super().__init__(parent)
        self.building = building
        self.setWindowTitle("건물 정보" if building else "새 건물 추가")
        self.setModal(True)
        self.setup_ui()

        if building:
            self.load_building_data()

    def setup_ui(self):
        """UI 설정"""
        layout = QFormLayout(self)

        # Building name
        self.name_input = QLineEdit()
        layout.addRow("건물명:", self.name_input)

        # Address
        self.address_input = QLineEdit()
        layout.addRow("주소:", self.address_input)

        # Building type
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "단독주택", "공동주택", "제1종 근린생활시설", "제2종 근린생활시설",
            "문화 및 집회시설", "판매시설", "운수시설", "의료시설", "교육연구시설",
            "노유자시설", "수련시설", "운동시설", "업무시설", "숙박시설",
            "위락시설", "공장", "창고시설", "위험물저장 및 처리시설",
            "자동차관련시설", "동물 및 식물관련시설", "분묘관련시설",
            "관광휴게시설", "기타"
        ])
        layout.addRow("건축물용도:", self.type_combo)

        # Approval date
        self.approval_date_edit = QDateEdit()
        self.approval_date_edit.setCalendarPopup(True)
        self.approval_date_edit.setDate(QDate.currentDate())
        layout.addRow("건축사용승인일:", self.approval_date_edit)

        # Floor area
        self.floor_area_input = QLineEdit()
        layout.addRow("연면적 (m²):", self.floor_area_input)

        # Manager name
        self.manager_name_input = QLineEdit()
        layout.addRow("관계인명:", self.manager_name_input)

        # Manager phone
        self.manager_phone_input = QLineEdit()
        self.manager_phone_input.setPlaceholderText("010-0000-0000")
        layout.addRow("관계인연락처:", self.manager_phone_input)

        # Manager email
        self.manager_email_input = QLineEdit()
        self.manager_email_input.setPlaceholderText("example@email.com")
        layout.addRow("관계인이메일:", self.manager_email_input)

        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def load_building_data(self):
        """기존 건물 데이터 로드"""
        self.name_input.setText(self.building.name)
        self.address_input.setText(self.building.address)
        if self.building.building_type:
            index = self.type_combo.findText(self.building.building_type)
            if index >= 0:
                self.type_combo.setCurrentIndex(index)
        self.approval_date_edit.setDate(QDate(
            self.building.approval_date.year,
            self.building.approval_date.month,
            self.building.approval_date.day
        ))
        if self.building.floor_area:
            self.floor_area_input.setText(str(self.building.floor_area))
        self.manager_name_input.setText(self.building.manager_name or "")
        self.manager_phone_input.setText(self.building.manager_phone or "")
        self.manager_email_input.setText(self.building.manager_email or "")

    def get_data(self):
        """입력된 데이터 반환"""
        data = {
            'name': self.name_input.text(),
            'address': self.address_input.text(),
            'building_type': self.type_combo.currentText(),
            'approval_date': self.approval_date_edit.date().toPyDate(),
            'floor_area': float(self.floor_area_input.text()) if self.floor_area_input.text() else 0,
            'manager_name': self.manager_name_input.text(),
            'manager_phone': self.manager_phone_input.text(),
            'manager_email': self.manager_email_input.text()
        }
        return data

class BuildingManagerWidget(QWidget):
    """건물 관리 위젯"""

    def __init__(self, db_manager, scheduler):
        super().__init__()
        self.db = db_manager
        self.scheduler = scheduler
        self.setup_ui()
        self.load_buildings()

    def setup_ui(self):
        """UI 설정"""
        layout = QVBoxLayout(self)

        # Controls
        controls_layout = QHBoxLayout()

        add_btn = QPushButton("➕ 새 건물 추가")
        add_btn.clicked.connect(self.add_building)
        controls_layout.addWidget(add_btn)

        edit_btn = QPushButton("✏️ 수정")
        edit_btn.clicked.connect(self.edit_building)
        controls_layout.addWidget(edit_btn)

        delete_btn = QPushButton("🗑️ 삭제")
        delete_btn.clicked.connect(self.delete_building)
        controls_layout.addWidget(delete_btn)

        controls_layout.addStretch()

        generate_btn = QPushButton("📅 선택 건물 점검 일정 생성")
        generate_btn.clicked.connect(self.generate_inspections)
        controls_layout.addWidget(generate_btn)

        layout.addLayout(controls_layout)

        # Building table
        self.building_table = QTableWidget()
        self.building_table.setColumnCount(9)
        self.building_table.setHorizontalHeaderLabels([
            "ID", "건물명", "주소", "용도", "승인일", "연면적",
            "관계인", "연락처", "이메일"
        ])
        self.building_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.building_table.horizontalHeader().setStretchLastSection(True)
        self.building_table.setColumnHidden(0, True)  # Hide ID column
        layout.addWidget(self.building_table)

    def load_buildings(self):
        """건물 목록 로드"""
        buildings = self.db.get_all_buildings()
        self.building_table.setRowCount(len(buildings))

        for row, building in enumerate(buildings):
            # ID (hidden)
            self.building_table.setItem(row, 0, QTableWidgetItem(str(building.id)))

            # Building info
            self.building_table.setItem(row, 1, QTableWidgetItem(building.name))
            self.building_table.setItem(row, 2, QTableWidgetItem(building.address))
            self.building_table.setItem(row, 3, QTableWidgetItem(building.building_type or ""))

            if building.approval_date:
                self.building_table.setItem(row, 4, QTableWidgetItem(
                    building.approval_date.strftime('%Y-%m-%d')
                ))

            if building.floor_area:
                self.building_table.setItem(row, 5, QTableWidgetItem(f"{building.floor_area:.2f}"))

            # Manager info
            self.building_table.setItem(row, 6, QTableWidgetItem(building.manager_name or ""))
            self.building_table.setItem(row, 7, QTableWidgetItem(building.manager_phone or ""))
            self.building_table.setItem(row, 8, QTableWidgetItem(building.manager_email or ""))

    def add_building(self):
        """새 건물 추가"""
        dialog = BuildingDialog(self)
        if dialog.exec():
            try:
                data = dialog.get_data()
                building = self.db.add_building(**data)

                # Generate inspections for current year
                current_year = date.today().year
                self.scheduler.generate_annual_inspections(building.id, current_year)

                QMessageBox.information(self, "성공", "건물이 추가되었습니다.")
                self.load_buildings()
            except Exception as e:
                QMessageBox.critical(self, "오류", f"건물 추가 중 오류: {str(e)}")

    def edit_building(self):
        """건물 정보 수정"""
        current_row = self.building_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "경고", "수정할 건물을 선택하세요.")
            return

        building_id = int(self.building_table.item(current_row, 0).text())
        building = self.db.get_building_by_id(building_id)

        dialog = BuildingDialog(self, building)
        if dialog.exec():
            try:
                data = dialog.get_data()
                self.db.update_building(building_id, **data)
                QMessageBox.information(self, "성공", "건물 정보가 수정되었습니다.")
                self.load_buildings()
            except Exception as e:
                QMessageBox.critical(self, "오류", f"건물 수정 중 오류: {str(e)}")

    def delete_building(self):
        """건물 삭제"""
        current_row = self.building_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "경고", "삭제할 건물을 선택하세요.")
            return

        building_name = self.building_table.item(current_row, 1).text()

        reply = QMessageBox.question(
            self,
            "삭제 확인",
            f"'{building_name}' 건물을 삭제하시겠습니까?\n"
            "관련된 모든 점검 일정도 함께 삭제됩니다.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            building_id = int(self.building_table.item(current_row, 0).text())
            if self.db.delete_building(building_id):
                QMessageBox.information(self, "성공", "건물이 삭제되었습니다.")
                self.load_buildings()
            else:
                QMessageBox.critical(self, "오류", "건물 삭제 중 오류가 발생했습니다.")

    def generate_inspections(self):
        """선택 건물 점검 일정 생성"""
        current_row = self.building_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "경고", "점검 일정을 생성할 건물을 선택하세요.")
            return

        building_id = int(self.building_table.item(current_row, 0).text())
        building_name = self.building_table.item(current_row, 1).text()

        current_year = date.today().year
        inspections = self.scheduler.generate_annual_inspections(building_id, current_year)

        QMessageBox.information(
            self,
            "생성 완료",
            f"'{building_name}' 건물의 {current_year}년 점검 일정이 생성되었습니다.\n"
            f"생성된 점검: {len(inspections)}건"
        )