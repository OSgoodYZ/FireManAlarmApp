"""
Notification Service for Fire Inspection Management System
알림 서비스
"""

from datetime import datetime, date, timedelta
from plyer import notification
import platform

class NotificationService:
    """알림 서비스 클래스"""

    def __init__(self, db_manager):
        self.db = db_manager
        self.platform = platform.system()

    def send_notification(self, title, message, timeout=10):
        """
        데스크톱 알림 전송

        Args:
            title: 알림 제목
            message: 알림 메시지
            timeout: 표시 시간 (초)
        """
        try:
            # Use plyer for cross-platform notifications
            notification.notify(
                title=title,
                message=message,
                app_name='소방 점검 관리 시스템',
                timeout=timeout
            )
            return True
        except Exception as e:
            print(f"Notification error: {str(e)}")
            # Fallback: print to console
            print(f"[알림] {title}: {message}")
            return False

    def check_and_send_notifications(self):
        """
        대기중인 알림을 확인하고 전송
        """
        pending_notifications = self.db.get_pending_notifications()
        sent_count = 0

        for notif in pending_notifications:
            inspection = notif.inspection
            building = inspection.building

            # Prepare notification message
            title = f"점검 제출 마감 {notif.notification_type}"
            message = (
                f"건물: {building.name}\n"
                f"점검: {inspection.get_inspection_type_korean()}\n"
                f"마감일: {inspection.submission_deadline.strftime('%Y-%m-%d')}\n"
                f"{notif.message}"
            )

            # Send notification
            if self.send_notification(title, message):
                self.db.mark_notification_sent(notif.id)
                sent_count += 1

        return sent_count

    def create_test_notification(self):
        """
        테스트 알림 생성
        """
        title = "소방 점검 관리 시스템"
        message = "알림 기능이 정상적으로 작동합니다."
        return self.send_notification(title, message)

    def get_upcoming_deadlines(self, days_ahead=7):
        """
        다가오는 제출 마감일 조회

        Args:
            days_ahead: 앞으로 며칠까지 확인할지

        Returns:
            list: 다가오는 마감일 목록
        """
        deadline_date = date.today() + timedelta(days=days_ahead)
        inspections = self.db.session.query(
            self.db.session.query(type(self.db.add_inspection(
                building_id=1,
                inspection_type='test',
                year=2024,
                month=1
            ))).first().__class__
        ).filter(
            self.db.session.query(type(self.db.add_inspection(
                building_id=1,
                inspection_type='test',
                year=2024,
                month=1
            ))).first().__class__.status == 'inspected',
            self.db.session.query(type(self.db.add_inspection(
                building_id=1,
                inspection_type='test',
                year=2024,
                month=1
            ))).first().__class__.submission_deadline <= deadline_date,
            self.db.session.query(type(self.db.add_inspection(
                building_id=1,
                inspection_type='test',
                year=2024,
                month=1
            ))).first().__class__.submission_deadline >= date.today()
        ).all()

        deadlines = []
        for inspection in inspections:
            days_until = (inspection.submission_deadline - date.today()).days
            deadlines.append({
                'inspection': inspection,
                'building': inspection.building,
                'days_until': days_until
            })

        return sorted(deadlines, key=lambda x: x['days_until'])

    def send_daily_summary(self):
        """
        일일 요약 알림 전송
        """
        upcoming = self.get_upcoming_deadlines(days_ahead=7)

        if not upcoming:
            return

        # Group by days until deadline
        by_days = {}
        for item in upcoming:
            days = item['days_until']
            if days not in by_days:
                by_days[days] = []
            by_days[days].append(item)

        # Build summary message
        message_lines = []
        for days in sorted(by_days.keys()):
            items = by_days[days]
            if days == 0:
                message_lines.append(f"[오늘 마감] {len(items)}건")
            elif days == 1:
                message_lines.append(f"[내일 마감] {len(items)}건")
            else:
                message_lines.append(f"[{days}일 후 마감] {len(items)}건")

        title = "소방 점검 제출 마감 요약"
        message = "\n".join(message_lines)

        return self.send_notification(title, message, timeout=15)

    def schedule_all_notifications(self):
        """
        모든 점검에 대한 알림 스케줄링
        """
        inspections = self.db.session.query(
            self.db.session.query(type(self.db.add_inspection(
                building_id=1,
                inspection_type='test',
                year=2024,
                month=1
            ))).first().__class__
        ).filter(
            self.db.session.query(type(self.db.add_inspection(
                building_id=1,
                inspection_type='test',
                year=2024,
                month=1
            ))).first().__class__.status == 'inspected',
            self.db.session.query(type(self.db.add_inspection(
                building_id=1,
                inspection_type='test',
                year=2024,
                month=1
            ))).first().__class__.submission_deadline != None
        ).all()

        count = 0
        for inspection in inspections:
            # Check if notifications already exist
            existing = self.db.session.query(
                self.db.session.query(type(self.db.add_notification(
                    inspection_id=1,
                    notification_type='test',
                    scheduled_for=datetime.now()
                ))).first().__class__
            ).filter_by(inspection_id=inspection.id).first()

            if not existing:
                # Schedule notifications
                deadline = inspection.submission_deadline
                notification_days = [10, 5, 3, 1]

                for days_before in notification_days:
                    notification_date = deadline - timedelta(days=days_before)

                    if notification_date >= date.today():
                        notification_datetime = datetime.combine(
                            notification_date,
                            datetime.min.time().replace(hour=9)
                        )

                        self.db.add_notification(
                            inspection_id=inspection.id,
                            notification_type=f'D-{days_before}',
                            scheduled_for=notification_datetime,
                            message=f'점검 보고서 제출 마감 {days_before}일 전입니다.',
                            status='pending'
                        )
                        count += 1

        return count

# Test notification service
if __name__ == "__main__":
    from models.database import DatabaseManager

    db = DatabaseManager()
    notifier = NotificationService(db)

    # Test notification
    print("Sending test notification...")
    if notifier.create_test_notification():
        print("Test notification sent successfully!")
    else:
        print("Test notification failed")

    # Check upcoming deadlines
    deadlines = notifier.get_upcoming_deadlines()
    print(f"\nUpcoming deadlines: {len(deadlines)}")
    for item in deadlines[:5]:
        print(f"  - {item['building'].name}: {item['days_until']} days")

    db.close()