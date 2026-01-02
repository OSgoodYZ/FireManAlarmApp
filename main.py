"""
Fire Inspection Management System
소방 점검 관리 시스템

Main application entry point
"""

import sys
import os
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from ui.main_window import MainWindow
from models.database import DatabaseManager
from services.scheduler import InspectionScheduler
from datetime import date

def main():
    """메인 함수"""
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("소방 점검 관리 시스템")
    app.setApplicationDisplayName("소방 점검 관리 시스템")

    # Set application style
    app.setStyle('Fusion')

    try:
        # Initialize database
        db_manager = DatabaseManager('data/fireman.db')

        # Initialize scheduler
        scheduler = InspectionScheduler(db_manager)

        # Check if this is first run (no buildings in database)
        buildings = db_manager.get_all_buildings()
        if not buildings:
            reply = QMessageBox.question(
                None,
                "초기 설정",
                "데이터베이스가 비어있습니다.\n"
                "Excel 파일에서 건물 데이터를 가져오시겠습니까?\n\n"
                "템플릿 파일 위치:\n"
                "data/templates/건물정보_샘플데이터.xlsx",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Import sample data
                try:
                    from services.excel_import import ExcelImporter
                    importer = ExcelImporter(db_manager)

                    # Try to import sample data
                    sample_file = "data/templates/건물정보_샘플데이터.xlsx"
                    if os.path.exists(sample_file):
                        result = importer.import_from_excel(sample_file)

                        # Generate inspections for imported buildings
                        current_year = date.today().year
                        for building_id in result['building_ids']:
                            scheduler.generate_annual_inspections(building_id, current_year)

                        QMessageBox.information(
                            None,
                            "가져오기 완료",
                            f"샘플 데이터를 가져왔습니다.\n\n"
                            f"성공: {result['success']}건\n"
                            f"실패: {result['failed']}건"
                        )
                    else:
                        QMessageBox.warning(
                            None,
                            "파일 없음",
                            "샘플 데이터 파일을 찾을 수 없습니다.\n"
                            "프로그램을 계속 진행합니다."
                        )
                except Exception as e:
                    QMessageBox.critical(
                        None,
                        "오류",
                        f"데이터 가져오기 중 오류 발생:\n{str(e)}"
                    )

        # Create and show main window
        window = MainWindow(db_manager, scheduler)
        window.show()

        # Send test notification on first run
        from services.notifier import NotificationService
        notifier = NotificationService(db_manager)
        notifier.create_test_notification()

        # Run application
        sys.exit(app.exec())

    except Exception as e:
        QMessageBox.critical(
            None,
            "시작 오류",
            f"프로그램을 시작할 수 없습니다:\n{str(e)}"
        )
        sys.exit(1)

if __name__ == "__main__":
    main()