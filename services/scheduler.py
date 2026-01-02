"""
Inspection Scheduling Service
점검 일정 계산 및 관리 서비스
"""

from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta
from models.database import DatabaseManager, Building, Inspection

class InspectionScheduler:
    """점검 일정 관리 클래스"""

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def calculate_inspection_months(self, approval_date):
        """
        건축사용승인일을 기준으로 점검 월 계산

        Returns:
            dict: {
                'operational': [month1, month2],  # 작동기능점검 (연 2회)
                'comprehensive': month  # 종합정밀점검 (연 1회)
            }
        """
        approval_month = approval_date.month

        # 작동기능점검: 승인월, 승인월+6개월
        operational_month1 = approval_month
        operational_month2 = ((approval_month - 1 + 6) % 12) + 1

        # 종합정밀점검: 승인월
        comprehensive_month = approval_month

        return {
            'operational': [operational_month1, operational_month2],
            'comprehensive': comprehensive_month
        }

    def generate_annual_inspections(self, building_id, year):
        """
        특정 건물의 연간 점검 일정 생성

        Args:
            building_id: 건물 ID
            year: 점검 연도
        """
        building = self.db.get_building_by_id(building_id)
        if not building:
            return None

        inspection_months = self.calculate_inspection_months(building.approval_date)
        inspections_created = []

        # 작동기능점검 (연 2회)
        for month in inspection_months['operational']:
            # Check if inspection already exists
            existing = self.db.session.query(Inspection).filter_by(
                building_id=building_id,
                inspection_type='operational',
                year=year,
                month=month
            ).first()

            if not existing:
                inspection = self.db.add_inspection(
                    building_id=building_id,
                    inspection_type='operational',
                    year=year,
                    month=month,
                    scheduled_date=date(year, month, 15),  # Default to 15th of the month
                    status='pending'
                )
                inspections_created.append(inspection)

        # 종합정밀점검 (연 1회)
        comprehensive_month = inspection_months['comprehensive']
        existing = self.db.session.query(Inspection).filter_by(
            building_id=building_id,
            inspection_type='comprehensive',
            year=year,
            month=comprehensive_month
        ).first()

        if not existing:
            inspection = self.db.add_inspection(
                building_id=building_id,
                inspection_type='comprehensive',
                year=year,
                month=comprehensive_month,
                scheduled_date=date(year, comprehensive_month, 15),
                status='pending'
            )
            inspections_created.append(inspection)

        return inspections_created

    def generate_all_building_inspections(self, year):
        """
        모든 건물의 연간 점검 일정 생성

        Args:
            year: 점검 연도
        """
        buildings = self.db.get_all_buildings()
        all_inspections = []

        for building in buildings:
            inspections = self.generate_annual_inspections(building.id, year)
            if inspections:
                all_inspections.extend(inspections)

        return all_inspections

    def calculate_submission_deadline(self, inspection_date):
        """
        점검일로부터 제출 마감일 계산 (7일 후)

        Args:
            inspection_date: 점검 실시일

        Returns:
            date: 제출 마감일
        """
        return inspection_date + timedelta(days=7)

    def update_inspection_completed(self, inspection_id, actual_date):
        """
        점검 완료 처리

        Args:
            inspection_id: 점검 ID
            actual_date: 실제 점검일
        """
        submission_deadline = self.calculate_submission_deadline(actual_date)

        inspection = self.db.update_inspection_status(
            inspection_id,
            status='inspected',
            actual_date=actual_date,
            submission_deadline=submission_deadline
        )

        # Schedule notifications for submission deadline
        if inspection:
            self._schedule_deadline_notifications(inspection_id, submission_deadline)

        return inspection

    def _schedule_deadline_notifications(self, inspection_id, deadline):
        """
        제출 마감일 알림 스케줄링

        Args:
            inspection_id: 점검 ID
            deadline: 제출 마감일
        """
        notification_days = [10, 5, 3, 1]  # D-10, D-5, D-3, D-1

        for days_before in notification_days:
            notification_date = deadline - timedelta(days=days_before)

            # Only schedule if notification date is in the future
            if notification_date >= date.today():
                # Set notification time to 9 AM
                notification_datetime = datetime.combine(notification_date, datetime.min.time().replace(hour=9))

                self.db.add_notification(
                    inspection_id=inspection_id,
                    notification_type=f'D-{days_before}',
                    scheduled_for=notification_datetime,
                    message=f'점검 보고서 제출 마감 {days_before}일 전입니다.',
                    status='pending'
                )

    def mark_inspection_submitted(self, inspection_id, submission_date):
        """
        점검 보고서 제출 완료 처리

        Args:
            inspection_id: 점검 ID
            submission_date: 제출일
        """
        return self.db.update_inspection_status(
            inspection_id,
            status='submitted',
            submission_date=submission_date
        )

    def get_monthly_inspections(self, year, month):
        """
        특정 월의 점검 일정 조회

        Args:
            year: 연도
            month: 월

        Returns:
            list: 점검 일정 목록
        """
        inspections = self.db.get_inspections_for_month(year, month)

        # Include building information
        result = []
        for inspection in inspections:
            building = inspection.building
            result.append({
                'inspection': inspection,
                'building': building,
                'type_korean': inspection.get_inspection_type_korean(),
                'd_day': self._calculate_d_day(inspection)
            })

        return result

    def _calculate_d_day(self, inspection):
        """
        D-Day 계산

        Args:
            inspection: 점검 객체

        Returns:
            str or int: D-Day 문자열 또는 일수
        """
        if inspection.status == 'submitted':
            return '완료'
        elif inspection.status == 'inspected' and inspection.submission_deadline:
            days_until = (inspection.submission_deadline - date.today()).days
            if days_until < 0:
                return f'초과 {abs(days_until)}일'
            elif days_until == 0:
                return 'D-Day'
            else:
                return f'D-{days_until}'
        else:
            return '점검 예정'

    def get_overdue_inspections(self):
        """
        제출 기한이 지난 점검 조회

        Returns:
            list: 기한 초과 점검 목록
        """
        inspections = self.db.session.query(Inspection).filter(
            Inspection.status == 'inspected',
            Inspection.submission_deadline < date.today()
        ).all()

        result = []
        for inspection in inspections:
            result.append({
                'inspection': inspection,
                'building': inspection.building,
                'days_overdue': (date.today() - inspection.submission_deadline).days
            })

        return result

# Test scheduler
if __name__ == "__main__":
    from models.database import DatabaseManager

    db = DatabaseManager()
    scheduler = InspectionScheduler(db)

    # Get all buildings and generate 2024 inspections
    buildings = db.get_all_buildings()
    if buildings:
        building = buildings[0]
        print(f"Generating inspections for: {building.name}")

        # Calculate inspection months
        months = scheduler.calculate_inspection_months(building.approval_date)
        print(f"Inspection months: {months}")

        # Generate 2024 inspections
        inspections = scheduler.generate_annual_inspections(building.id, 2024)
        print(f"Created {len(inspections)} inspections")

        # Get monthly inspections
        monthly = scheduler.get_monthly_inspections(2024, 3)
        print(f"March 2024 inspections: {len(monthly)}")

    db.close()