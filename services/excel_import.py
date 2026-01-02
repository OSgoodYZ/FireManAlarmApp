"""
Excel Import Service for Fire Inspection Management System
Excel 파일 가져오기 서비스
"""

import openpyxl
from datetime import datetime, date

class ExcelImporter:
    """Excel 파일 가져오기 클래스"""

    def __init__(self, db_manager):
        self.db = db_manager

    def import_from_excel(self, file_path):
        """
        Excel 파일에서 건물 데이터 가져오기

        Args:
            file_path: Excel 파일 경로

        Returns:
            dict: {
                'success': 성공 건수,
                'failed': 실패 건수,
                'duplicates': 중복 건수,
                'errors': 오류 목록,
                'building_ids': 생성된 건물 ID 목록
            }
        """
        result = {
            'success': 0,
            'failed': 0,
            'duplicates': 0,
            'errors': [],
            'building_ids': []
        }

        try:
            # Read Excel file
            wb = openpyxl.load_workbook(file_path, data_only=True)

            # Try to find the main sheet
            if "건물정보" in wb.sheetnames:
                ws = wb["건물정보"]
            else:
                ws = wb.active

            # Find header row (look for "건물명" in the first 3 rows)
            header_row = None
            for row in range(1, 4):
                for col in range(1, ws.max_column + 1):
                    cell_value = ws.cell(row=row, column=col).value
                    if cell_value and "건물명" in str(cell_value):
                        header_row = row
                        break
                if header_row:
                    break

            if not header_row:
                raise ValueError("헤더를 찾을 수 없습니다. '건물명' 열이 필요합니다.")

            # Get column mapping
            columns = {}
            for col in range(1, ws.max_column + 1):
                header = ws.cell(row=header_row, column=col).value
                if header:
                    columns[col] = header

            # Process data rows
            for row in range(header_row + 1, ws.max_row + 1):
                # Skip empty rows
                if not ws.cell(row=row, column=1).value:
                    continue

                try:
                    # Extract data
                    data = {}
                    for col, header in columns.items():
                        value = ws.cell(row=row, column=col).value

                        # Map Excel columns to database fields
                        if "건물명" in header:
                            data['name'] = str(value) if value else None
                        elif "주소" in header:
                            data['address'] = str(value) if value else None
                        elif "건축물용도" in header or "용도" in header:
                            data['building_type'] = str(value) if value else None
                        elif "건축사용승인일" in header or "승인일" in header:
                            if value:
                                if isinstance(value, datetime):
                                    data['approval_date'] = value.date()
                                elif isinstance(value, date):
                                    data['approval_date'] = value
                                else:
                                    # Try to parse string date
                                    try:
                                        data['approval_date'] = datetime.strptime(str(value), "%Y-%m-%d").date()
                                    except:
                                        data['approval_date'] = None
                        elif "연면적" in header:
                            if value:
                                try:
                                    # Remove any non-numeric characters except dots
                                    clean_value = str(value).replace(',', '').replace('m²', '').strip()
                                    data['floor_area'] = float(clean_value)
                                except:
                                    data['floor_area'] = 0
                        elif "관계인명" in header or "관리자" in header:
                            data['manager_name'] = str(value) if value else None
                        elif "관계인연락처" in header or "연락처" in header:
                            data['manager_phone'] = str(value) if value else None
                        elif "관계인이메일" in header or "이메일" in header:
                            data['manager_email'] = str(value) if value else None

                    # Validate required fields
                    if not data.get('name'):
                        result['failed'] += 1
                        result['errors'].append(f"행 {row}: 건물명이 없습니다")
                        continue

                    if not data.get('address'):
                        result['failed'] += 1
                        result['errors'].append(f"행 {row}: 주소가 없습니다")
                        continue

                    if not data.get('approval_date'):
                        result['failed'] += 1
                        result['errors'].append(f"행 {row}: 건축사용승인일이 없거나 잘못된 형식입니다")
                        continue

                    # Check for duplicates
                    from models.database import Building
                    existing = self.db.session.query(Building).filter_by(
                        name=data['name'],
                        address=data['address']
                    ).first()

                    if existing:
                        result['duplicates'] += 1
                        result['errors'].append(f"행 {row}: '{data['name']}' 건물이 이미 존재합니다")
                        continue

                    # Add building to database
                    building = self.db.add_building(**data)
                    result['building_ids'].append(building.id)
                    result['success'] += 1

                except Exception as e:
                    # Reset session on error
                    self.db.session.rollback()
                    result['failed'] += 1
                    result['errors'].append(f"행 {row}: {str(e)}")

            wb.close()

        except Exception as e:
            raise Exception(f"Excel 파일 처리 중 오류: {str(e)}")

        return result

    def validate_phone_number(self, phone):
        """
        전화번호 형식 검증 및 정규화

        Args:
            phone: 전화번호 문자열

        Returns:
            str: 정규화된 전화번호 또는 None
        """
        if not phone:
            return None

        # Remove all non-numeric characters
        phone_clean = ''.join(filter(str.isdigit, str(phone)))

        # Check if it's a valid phone number length
        if len(phone_clean) in [10, 11]:
            # Format as 000-0000-0000 or 00-0000-0000
            if len(phone_clean) == 11:
                return f"{phone_clean[:3]}-{phone_clean[3:7]}-{phone_clean[7:]}"
            else:
                return f"{phone_clean[:2]}-{phone_clean[2:6]}-{phone_clean[6:]}"

        return None

    def validate_email(self, email):
        """
        이메일 형식 검증

        Args:
            email: 이메일 문자열

        Returns:
            str: 이메일 또는 None
        """
        if not email:
            return None

        email = str(email).strip()

        # Basic email validation
        if '@' in email and '.' in email:
            return email

        return None

    def export_template(self, file_path):
        """
        빈 템플릿 Excel 파일 생성

        Args:
            file_path: 저장할 파일 경로
        """
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "건물정보"

        # Headers
        headers = [
            "건물명", "건물주소", "건축물용도", "건축사용승인일",
            "연면적(m²)", "관계인명", "관계인연락처", "관계인이메일"
        ]

        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)

        # Sample data
        sample_data = [
            "예시 건물", "충청남도 아산시 번영로 123", "업무시설",
            "2020-03-15", 1234.56, "홍길동", "010-1234-5678", "hong@example.com"
        ]

        for col, value in enumerate(sample_data, 1):
            ws.cell(row=2, column=col, value=value)

        # Format cells
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20

        wb.save(file_path)

# Test importer
if __name__ == "__main__":
    from models.database import DatabaseManager

    db = DatabaseManager()
    importer = ExcelImporter(db)

    # Test with sample data file
    test_file = "data/templates/건물정보_샘플데이터.xlsx"
    try:
        result = importer.import_from_excel(test_file)
        print(f"Import results:")
        print(f"  Success: {result['success']}")
        print(f"  Failed: {result['failed']}")
        print(f"  Duplicates: {result['duplicates']}")
        if result['errors']:
            print(f"  Errors:")
            for error in result['errors'][:5]:  # Show first 5 errors
                print(f"    - {error}")
    except Exception as e:
        print(f"Import failed: {str(e)}")

    db.close()