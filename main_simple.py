"""
Simple Fire Inspection Management System
간단한 소방 점검 관리 시스템
"""

import sys
import os
from datetime import date

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QLabel, QTableWidget,
    QTableWidgetItem, QMessageBox, QFileDialog, QTabWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from models.database import DatabaseManager
from services.scheduler import InspectionScheduler
from services.excel_import import ExcelImporter
from services.notifier import NotificationService

class SimpleMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fire Inspection Management System")
        self.setGeometry(100, 100, 1200, 700)

        # Initialize services
        self.db = DatabaseManager('data/fireman.db')
        self.scheduler = InspectionScheduler(self.db)
        self.excel_importer = ExcelImporter(self.db)
        self.notifier = NotificationService(self.db)

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Fire Inspection Management System")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        header_layout.addWidget(title)
        header_layout.addStretch()

        import_btn = QPushButton("Import Excel")
        import_btn.clicked.connect(self.import_excel)
        header_layout.addWidget(import_btn)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_data)
        header_layout.addWidget(refresh_btn)

        layout.addLayout(header_layout)

        # Tabs
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # Dashboard tab
        dashboard = self.create_dashboard()
        self.tabs.addTab(dashboard, "Dashboard")

        # Buildings tab
        buildings = self.create_buildings_tab()
        self.tabs.addTab(buildings, "Buildings")

        # Status bar
        self.status_bar = self.statusBar()
        self.update_status()

    def create_dashboard(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Title
        title = QLabel(f"Monthly Inspection Status - {date.today().strftime('%Y-%m')}")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(title)

        # Stats
        self.stats_label = QLabel("Loading...")
        layout.addWidget(self.stats_label)

        # Table
        self.dashboard_table = QTableWidget()
        self.dashboard_table.setColumnCount(5)
        self.dashboard_table.setHorizontalHeaderLabels([
            "Building", "Type", "Scheduled", "Status", "D-Day"
        ])
        layout.addWidget(self.dashboard_table)

        return widget

    def create_buildings_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Controls
        controls = QHBoxLayout()
        add_btn = QPushButton("Add Building")
        add_btn.clicked.connect(self.add_building)
        controls.addWidget(add_btn)

        generate_btn = QPushButton("Generate Inspections")
        generate_btn.clicked.connect(self.generate_inspections)
        controls.addWidget(generate_btn)
        controls.addStretch()

        layout.addLayout(controls)

        # Table
        self.building_table = QTableWidget()
        self.building_table.setColumnCount(5)
        self.building_table.setHorizontalHeaderLabels([
            "ID", "Name", "Address", "Type", "Approval Date"
        ])
        self.building_table.setColumnHidden(0, True)
        layout.addWidget(self.building_table)

        return widget

    def load_data(self):
        # Load buildings
        buildings = self.db.get_all_buildings()
        self.building_table.setRowCount(len(buildings))

        for row, building in enumerate(buildings):
            self.building_table.setItem(row, 0, QTableWidgetItem(str(building.id)))
            self.building_table.setItem(row, 1, QTableWidgetItem(building.name))
            self.building_table.setItem(row, 2, QTableWidgetItem(building.address))
            self.building_table.setItem(row, 3, QTableWidgetItem(building.building_type or ""))
            if building.approval_date:
                self.building_table.setItem(row, 4, QTableWidgetItem(
                    building.approval_date.strftime('%Y-%m-%d')
                ))

        # Load monthly inspections
        year = date.today().year
        month = date.today().month
        inspections = self.scheduler.get_monthly_inspections(year, month)

        self.dashboard_table.setRowCount(len(inspections))
        for row, data in enumerate(inspections):
            inspection = data['inspection']
            building = data['building']

            self.dashboard_table.setItem(row, 0, QTableWidgetItem(building.name))
            self.dashboard_table.setItem(row, 1, QTableWidgetItem(data['type_korean']))
            if inspection.scheduled_date:
                self.dashboard_table.setItem(row, 2, QTableWidgetItem(
                    inspection.scheduled_date.strftime('%Y-%m-%d')
                ))
            self.dashboard_table.setItem(row, 3, QTableWidgetItem(inspection.status))
            self.dashboard_table.setItem(row, 4, QTableWidgetItem(str(data['d_day'])))

        # Update stats
        total = len(inspections)
        pending = sum(1 for i in inspections if i['inspection'].status == 'pending')
        completed = sum(1 for i in inspections if i['inspection'].status == 'submitted')
        self.stats_label.setText(f"Total: {total} | Pending: {pending} | Completed: {completed}")

        self.update_status()

    def import_excel(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Excel File", "", "Excel Files (*.xlsx *.xls)"
        )

        if file_path:
            try:
                result = self.excel_importer.import_from_excel(file_path)

                # Generate inspections for imported buildings
                current_year = date.today().year
                for building_id in result['building_ids']:
                    self.scheduler.generate_annual_inspections(building_id, current_year)

                QMessageBox.information(
                    self, "Import Complete",
                    f"Success: {result['success']}\n"
                    f"Failed: {result['failed']}\n"
                    f"Duplicates: {result['duplicates']}"
                )
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Import Error", str(e))

    def add_building(self):
        # Simple add for testing - in production would use dialog
        try:
            building = self.db.add_building(
                name=f"New Building {date.today()}",
                address="Test Address",
                building_type="Office",
                approval_date=date.today(),
                floor_area=1000,
                manager_name="Manager",
                manager_phone="010-0000-0000"
            )
            self.scheduler.generate_annual_inspections(building.id, date.today().year)
            QMessageBox.information(self, "Success", "Building added")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def generate_inspections(self):
        year = date.today().year
        inspections = self.scheduler.generate_all_building_inspections(year)
        QMessageBox.information(
            self, "Complete",
            f"Generated {len(inspections)} inspections for {year}"
        )
        self.load_data()

    def update_status(self):
        buildings_count = len(self.db.get_all_buildings())
        pending_count = len(self.db.get_pending_inspections())
        self.status_bar.showMessage(
            f"Buildings: {buildings_count} | Pending Inspections: {pending_count}"
        )

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self, "Exit", "Are you sure you want to exit?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.close()
            event.accept()
        else:
            event.ignore()

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # Check if first run
    db = DatabaseManager('data/fireman.db')
    buildings = db.get_all_buildings()

    if not buildings:
        reply = QMessageBox.question(
            None, "First Run",
            "No buildings found. Import sample data?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                importer = ExcelImporter(db)
                # Try Korean sample files
                sample_file = "data/templates/건물정보_한글샘플.xlsx"
                if not os.path.exists(sample_file):
                    sample_file = "data/templates/building_data_sample.xlsx"
                if not os.path.exists(sample_file):
                    sample_file = "data/templates/건물정보_샘플데이터.xlsx"
                if os.path.exists(sample_file):
                    result = importer.import_from_excel(sample_file)
                    scheduler = InspectionScheduler(db)
                    for building_id in result['building_ids']:
                        scheduler.generate_annual_inspections(building_id, date.today().year)
                    QMessageBox.information(
                        None, "Success",
                        f"Imported {result['success']} buildings"
                    )
            except Exception as e:
                QMessageBox.critical(None, "Error", str(e))

    db.close()

    # Create main window
    window = SimpleMainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()