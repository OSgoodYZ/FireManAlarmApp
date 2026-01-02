"""
Simple test to verify all components work
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing Fire Inspection Management System...")
print("=" * 50)

# Test 1: Database
try:
    from models.database import DatabaseManager
    db = DatabaseManager('data/test.db')
    print("[OK] Database module loaded successfully")

    # Add test building
    from datetime import date
    building = db.add_building(
        name="Test Building",
        address="Test Address",
        building_type="Office",
        approval_date=date(2020, 3, 15),
        floor_area=1000.0,
        manager_name="Test Manager",
        manager_phone="010-0000-0000"
    )
    print(f"[OK] Test building created: {building.name}")
    db.close()
except Exception as e:
    print(f"[ERROR] Database error: {e}")

# Test 2: Scheduler
try:
    from services.scheduler import InspectionScheduler
    db = DatabaseManager('data/test.db')
    scheduler = InspectionScheduler(db)
    print("[OK] Scheduler module loaded successfully")

    # Generate inspections
    inspections = scheduler.generate_annual_inspections(building.id, 2024)
    print(f"[OK] Generated {len(inspections)} inspections for 2024")
    db.close()
except Exception as e:
    print(f"[ERROR] Scheduler error: {e}")

# Test 3: Excel Import
try:
    from services.excel_import import ExcelImporter
    print("[OK] Excel import module loaded successfully")
except Exception as e:
    print(f"[ERROR] Excel import error: {e}")

# Test 4: Notifier
try:
    from services.notifier import NotificationService
    db = DatabaseManager('data/test.db')
    notifier = NotificationService(db)
    print("[OK] Notification module loaded successfully")
    db.close()
except Exception as e:
    print(f"[ERROR] Notifier error: {e}")

# Test 5: PyQt6
try:
    from PyQt6.QtWidgets import QApplication
    app = QApplication([])
    print("[OK] PyQt6 loaded successfully")
    app.quit()
except Exception as e:
    print(f"[ERROR] PyQt6 error: {e}")

print("=" * 50)
print("Component testing complete!")

# Clean up test database
try:
    os.remove('data/test.db')
    print("Test database cleaned up")
except:
    pass