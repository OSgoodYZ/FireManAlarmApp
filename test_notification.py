"""
알림 기능 테스트 스크립트
Notification Test Script
"""

import sys
import os
from datetime import date, timedelta

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.database import DatabaseManager
from services.notifier import NotificationService
from services.scheduler import InspectionScheduler

def test_notification():
    """테스트 알림 발송"""
    print("=" * 50)
    print("소방 점검 알림 시스템 테스트")
    print("=" * 50)

    # 1. 기본 테스트 알림
    db = DatabaseManager('data/fireman.db')
    notifier = NotificationService(db)

    print("\n1. 기본 테스트 알림 발송 중...")
    success = notifier.create_test_notification()
    if success:
        print("   [OK] 테스트 알림이 성공적으로 전송되었습니다!")
    else:
        print("   [ERROR] 알림 전송에 실패했습니다.")

    # 2. D-Day 알림 시뮬레이션
    print("\n2. D-Day 알림 시뮬레이션...")

    # 가장 최근 점검 찾기
    pending_inspections = db.get_pending_inspections()

    if pending_inspections:
        inspection = pending_inspections[0]
        building = inspection.building

        # 테스트용 D-1 알림 생성
        title = f"[경고] 점검 제출 마감 D-1"
        message = (
            f"건물: {building.name}\n"
            f"점검: {inspection.get_inspection_type_korean()}\n"
            f"마감일: 내일까지!\n"
            f"신속히 제출 바랍니다."
        )

        print(f"   건물: {building.name}")
        print(f"   점검 유형: {inspection.get_inspection_type_korean()}")
        print(f"   알림 발송 중...")

        success = notifier.send_notification(title, message)
        if success:
            print("   [OK] D-Day 알림이 성공적으로 전송되었습니다!")
        else:
            print("   [ERROR] D-Day 알림 전송에 실패했습니다.")
    else:
        print("   [INFO] 대기 중인 점검이 없습니다.")

    # 3. 알림 스케줄 확인
    print("\n3. 예정된 알림 확인...")
    notifications = db.get_pending_notifications()

    if notifications:
        print(f"   총 {len(notifications)}개의 알림이 대기 중입니다:")
        for notif in notifications[:5]:  # 최대 5개만 표시
            print(f"   - {notif.notification_type}: {notif.inspection.building.name}")
    else:
        print("   [INFO] 대기 중인 알림이 없습니다.")

    db.close()

    print("\n" + "=" * 50)
    print("테스트 완료! 윈도우 알림을 확인하세요.")
    print("=" * 50)

def create_sample_notifications():
    """샘플 알림 데이터 생성"""
    db = DatabaseManager('data/fireman.db')
    scheduler = InspectionScheduler(db)

    print("\n샘플 알림 생성 중...")

    # 모든 pending 점검에 대해 알림 스케줄 생성
    inspections = db.get_pending_inspections()
    count = 0

    for inspection in inspections[:3]:  # 최대 3개만
        # 점검 완료로 표시하면 자동으로 D-Day 알림이 스케줄됨
        inspection.status = 'completed'
        inspection.inspection_date = date.today()
        inspection.submission_deadline = date.today() + timedelta(days=7)

        # D-Day 알림 생성
        scheduler.schedule_submission_notifications(inspection.id)
        count += 1

        print(f"   - {inspection.building.name}: 알림 스케줄 생성 완료")

    db.session.commit()
    print(f"   총 {count}개 건물의 알림이 생성되었습니다.")

    db.close()

if __name__ == "__main__":
    import sys

    print("알림 테스트를 시작합니다...")
    print("(Windows 알림 센터에서 확인하세요)\n")

    # 기본 테스트
    test_notification()

    # 샘플 알림 생성 (명령줄 인수로 확인)
    if len(sys.argv) > 1 and sys.argv[1] == 'create':
        create_sample_notifications()
        print("\n샘플 알림이 생성되었습니다. 메인 프로그램에서 확인하세요.")
    else:
        print("\n샘플 알림을 생성하려면: python test_notification.py create")