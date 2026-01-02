"""
Database models and setup for Fire Inspection Management System
소방 점검 관리 시스템 데이터베이스 모델
"""

from sqlalchemy import create_engine, Column, Integer, String, Date, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, date
import os

Base = declarative_base()

class Building(Base):
    """건물 정보 테이블"""
    __tablename__ = 'buildings'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)  # 건물명
    address = Column(String(200), nullable=False)  # 주소
    building_type = Column(String(50))  # 건축물용도
    approval_date = Column(Date, nullable=False)  # 건축사용승인일
    floor_area = Column(Float)  # 연면적 (m²)
    manager_name = Column(String(50))  # 관계인명
    manager_phone = Column(String(20))  # 관계인연락처
    manager_email = Column(String(100))  # 관계인이메일
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relationships
    inspections = relationship("Inspection", back_populates="building", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Building(name='{self.name}', address='{self.address}')>"

class Inspection(Base):
    """점검 일정 테이블"""
    __tablename__ = 'inspections'

    id = Column(Integer, primary_key=True)
    building_id = Column(Integer, ForeignKey('buildings.id'), nullable=False)
    inspection_type = Column(String(20), nullable=False)  # 'operational' or 'comprehensive'
    year = Column(Integer, nullable=False)  # 점검 연도
    month = Column(Integer, nullable=False)  # 점검 예정월
    scheduled_date = Column(Date)  # 점검 예정일
    actual_date = Column(Date)  # 실제 점검일
    submission_deadline = Column(Date)  # 제출 마감일 (점검일 + 7일)
    submission_date = Column(Date)  # 실제 제출일
    status = Column(String(20), default='pending')  # pending, inspected, submitted, overdue
    notes = Column(Text)  # 비고
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Relationships
    building = relationship("Building", back_populates="inspections")
    notifications = relationship("Notification", back_populates="inspection", cascade="all, delete-orphan")

    def get_inspection_type_korean(self):
        """점검 유형을 한글로 반환"""
        return "작동기능점검" if self.inspection_type == "operational" else "종합정밀점검"

    def __repr__(self):
        return f"<Inspection(building_id={self.building_id}, type='{self.inspection_type}', year={self.year}, month={self.month})>"

class Notification(Base):
    """알림 테이블"""
    __tablename__ = 'notifications'

    id = Column(Integer, primary_key=True)
    inspection_id = Column(Integer, ForeignKey('inspections.id'), nullable=False)
    notification_type = Column(String(20))  # 'D-10', 'D-5', 'D-3', 'D-1', 'overdue'
    scheduled_for = Column(DateTime, nullable=False)  # 알림 예정 시각
    sent_at = Column(DateTime)  # 실제 전송 시각
    status = Column(String(20), default='pending')  # pending, sent, failed
    message = Column(Text)  # 알림 메시지
    created_at = Column(DateTime, default=datetime.now)

    # Relationships
    inspection = relationship("Inspection", back_populates="notifications")

    def __repr__(self):
        return f"<Notification(inspection_id={self.inspection_id}, type='{self.notification_type}', status='{self.status}')>"

class DatabaseManager:
    """데이터베이스 관리 클래스"""

    def __init__(self, db_path='data/fireman.db'):
        """Initialize database connection"""
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        # Create engine
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False)
        Base.metadata.create_all(self.engine)

        # Create session factory
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def add_building(self, **kwargs):
        """건물 추가"""
        building = Building(**kwargs)
        self.session.add(building)
        self.session.commit()
        return building

    def get_all_buildings(self):
        """모든 건물 조회"""
        return self.session.query(Building).all()

    def get_building_by_id(self, building_id):
        """ID로 건물 조회"""
        return self.session.query(Building).filter_by(id=building_id).first()

    def update_building(self, building_id, **kwargs):
        """건물 정보 수정"""
        building = self.get_building_by_id(building_id)
        if building:
            for key, value in kwargs.items():
                setattr(building, key, value)
            building.updated_at = datetime.now()
            self.session.commit()
        return building

    def delete_building(self, building_id):
        """건물 삭제"""
        building = self.get_building_by_id(building_id)
        if building:
            self.session.delete(building)
            self.session.commit()
            return True
        return False

    def add_inspection(self, **kwargs):
        """점검 일정 추가"""
        inspection = Inspection(**kwargs)
        self.session.add(inspection)
        self.session.commit()
        return inspection

    def get_inspections_for_month(self, year, month):
        """특정 년월의 점검 일정 조회"""
        return self.session.query(Inspection).filter_by(year=year, month=month).all()

    def get_pending_inspections(self):
        """미완료 점검 조회"""
        return self.session.query(Inspection).filter_by(status='pending').all()

    def update_inspection_status(self, inspection_id, status, **kwargs):
        """점검 상태 업데이트"""
        inspection = self.session.query(Inspection).filter_by(id=inspection_id).first()
        if inspection:
            inspection.status = status
            for key, value in kwargs.items():
                setattr(inspection, key, value)
            inspection.updated_at = datetime.now()
            self.session.commit()
        return inspection

    def add_notification(self, **kwargs):
        """알림 추가"""
        notification = Notification(**kwargs)
        self.session.add(notification)
        self.session.commit()
        return notification

    def get_pending_notifications(self):
        """대기중인 알림 조회"""
        return self.session.query(Notification).filter_by(status='pending').filter(
            Notification.scheduled_for <= datetime.now()
        ).all()

    def mark_notification_sent(self, notification_id):
        """알림 전송 완료 표시"""
        notification = self.session.query(Notification).filter_by(id=notification_id).first()
        if notification:
            notification.status = 'sent'
            notification.sent_at = datetime.now()
            self.session.commit()
        return notification

    def close(self):
        """데이터베이스 연결 종료"""
        self.session.close()

# Test database creation
if __name__ == "__main__":
    db = DatabaseManager()
    print("Database created successfully!")

    # Add sample building
    sample_building = db.add_building(
        name="테스트 빌딩",
        address="충청남도 아산시 테스트로 123",
        building_type="업무시설",
        approval_date=date(2020, 3, 15),
        floor_area=1234.56,
        manager_name="홍길동",
        manager_phone="010-1234-5678",
        manager_email="test@example.com"
    )
    print(f"Sample building added: {sample_building}")

    db.close()