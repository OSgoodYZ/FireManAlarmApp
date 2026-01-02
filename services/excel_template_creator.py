"""
Excel Template Creator for Fire Inspection Management System
소방 점검 관리 시스템용 Excel 템플릿 생성기
"""

import openpyxl
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import datetime, timedelta
import random
import os

class ExcelTemplateCreator:
    def __init__(self):
        self.wb = Workbook()

        # Color schemes
        self.header_fill = PatternFill(start_color="2F75B5", end_color="2F75B5", fill_type="solid")
        self.required_fill = PatternFill(start_color="FFE5E5", end_color="FFE5E5", fill_type="solid")
        self.optional_fill = PatternFill(start_color="E5F3FF", end_color="E5F3FF", fill_type="solid")
        self.header_font = Font(bold=True, color="FFFFFF")
        self.center_alignment = Alignment(horizontal="center", vertical="center")
        self.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def create_basic_template(self, output_path):
        """Create basic template with required fields only"""
        # Remove default sheet and create new ones
        self.wb.remove(self.wb.active)

        # Sheet 1: Building Data
        ws_main = self.wb.create_sheet("건물정보")

        headers = [
            ("건물명", "Building Name", True, 25),
            ("건물주소", "Address", True, 40),
            ("건축물용도", "Building Type", True, 20),
            ("건축사용승인일", "Approval Date", True, 15),
            ("연면적(m²)", "Floor Area", True, 12),
            ("관계인명", "Manager Name", True, 15),
            ("관계인연락처", "Manager Phone", True, 15),
            ("관계인이메일", "Manager Email", False, 25),
        ]

        # Write headers
        for col, (korean, english, required, width) in enumerate(headers, 1):
            cell = ws_main.cell(row=1, column=col, value=korean)
            cell.fill = self.header_fill
            cell.font = self.header_font
            cell.alignment = self.center_alignment
            cell.border = self.border

            # English subtitle
            subcell = ws_main.cell(row=2, column=col, value=english)
            subcell.fill = self.required_fill if required else self.optional_fill
            subcell.alignment = self.center_alignment
            subcell.border = self.border

            # Set column width
            ws_main.column_dimensions[get_column_letter(col)].width = width

        # Freeze top 2 rows
        ws_main.freeze_panes = 'A3'

        # Sheet 2: Dropdown Lists
        ws_dropdown = self.wb.create_sheet("드롭다운목록")

        # Building types
        building_types = [
            "단독주택", "공동주택", "제1종 근린생활시설", "제2종 근린생활시설",
            "문화 및 집회시설", "판매시설", "운수시설", "의료시설", "교육연구시설",
            "노유자시설", "수련시설", "운동시설", "업무시설", "숙박시설", "위락시설",
            "공장", "창고시설", "위험물저장 및 처리시설", "자동차관련시설",
            "동물 및 식물관련시설", "분묘관련시설", "관광휴게시설", "기타"
        ]

        ws_dropdown.cell(row=1, column=1, value="건축물용도").font = Font(bold=True)
        for idx, btype in enumerate(building_types, 2):
            ws_dropdown.cell(row=idx, column=1, value=btype)

        # Add data validation for building type
        dv = DataValidation(type="list", formula1=f"드롭다운목록!$A$2:$A${len(building_types)+1}")
        dv.add('C3:C1000')
        ws_main.add_data_validation(dv)

        # Sheet 3: Instructions
        ws_guide = self.wb.create_sheet("작성가이드")
        instructions = [
            ("작성 가이드", "제목", 1, 1),
            ("", "", 2, 1),
            ("1. 필수 입력 사항", "섹션", 3, 1),
            ("   - 빨간색 배경의 항목은 반드시 입력해야 합니다", "내용", 4, 1),
            ("   - 파란색 배경의 항목은 선택사항입니다", "내용", 5, 1),
            ("", "", 6, 1),
            ("2. 날짜 형식", "섹션", 7, 1),
            ("   - YYYY-MM-DD 형식으로 입력 (예: 2024-03-15)", "내용", 8, 1),
            ("   - 슬래시(/)나 점(.)은 사용하지 마세요", "내용", 9, 1),
            ("", "", 10, 1),
            ("3. 전화번호 형식", "섹션", 11, 1),
            ("   - 하이픈(-)을 포함하여 입력 (예: 010-1234-5678)", "내용", 12, 1),
            ("", "", 13, 1),
            ("4. 건축물용도", "섹션", 14, 1),
            ("   - 드롭다운 목록에서 선택하세요", "내용", 15, 1),
            ("   - 직접 입력하지 마세요", "내용", 16, 1),
            ("", "", 17, 1),
            ("5. 연면적", "섹션", 18, 1),
            ("   - 숫자만 입력 (단위 m² 제외)", "내용", 19, 1),
            ("   - 소수점 2자리까지 입력 가능", "내용", 20, 1),
        ]

        for text, style, row, col in instructions:
            cell = ws_guide.cell(row=row, column=col, value=text)
            if style == "제목":
                cell.font = Font(bold=True, size=14)
            elif style == "섹션":
                cell.font = Font(bold=True, size=11)

        ws_guide.column_dimensions['A'].width = 60

        # Save template
        self.wb.save(output_path)
        print(f"Basic template created: {output_path}")

    def create_sample_data(self, output_path):
        """Create template with sample data for Asan city buildings"""
        self.create_basic_template(output_path)

        # Load the template
        wb = openpyxl.load_workbook(output_path)
        ws = wb["건물정보"]

        # Sample data for Asan buildings
        sample_buildings = [
            ("아산시청 본관", "충청남도 아산시 번영로 224", "업무시설", "2015-03-15", 12543.50, "김철수", "010-1234-5678", "kim@asan.go.kr"),
            ("아산시립도서관", "충청남도 아산시 시민로 456", "교육연구시설", "2018-06-20", 8765.25, "이영희", "010-2345-6789", "lee@asan.go.kr"),
            ("온양온천역사", "충청남도 아산시 온천대로 1155", "운수시설", "2008-11-10", 4532.00, "박민수", "010-3456-7890", "park@korail.com"),
            ("아산의료원", "충청남도 아산시 의료원로 100", "의료시설", "2012-04-25", 28450.75, "최의사", "010-4567-8901", "choi@amc.kr"),
            ("현대자동차 아산공장", "충청남도 아산시 현대로 50", "공장", "2005-09-30", 156780.00, "정현대", "010-5678-9012", "jung@hyundai.com"),
            ("롯데마트 아산점", "충청남도 아산시 번영로 225", "판매시설", "2010-12-15", 18920.50, "김롯데", "010-6789-0123", "kim@lotte.com"),
            ("아산시민체육관", "충청남도 아산시 체육관로 15", "운동시설", "2013-07-20", 9870.25, "이체육", "010-7890-1234", "lee@sports.kr"),
            ("아산소방서", "충청남도 아산시 소방로 119", "업무시설", "2009-02-28", 5420.00, "박소방", "010-8901-2345", "park@fire.kr"),
            ("아산문화예술회관", "충청남도 아산시 문화로 77", "문화 및 집회시설", "2016-10-10", 11250.75, "최문화", "010-9012-3456", "choi@culture.kr"),
            ("그린아파트 101동", "충청남도 아산시 아파트로 101", "공동주택", "2019-05-15", 8540.50, "강관리", "010-1111-2222", "kang@green.kr"),
            ("그린아파트 102동", "충청남도 아산시 아파트로 102", "공동주택", "2019-05-15", 8540.50, "강관리", "010-1111-2222", "kang@green.kr"),
            ("아산시청소년수련관", "충청남도 아산시 청소년로 200", "수련시설", "2014-08-30", 6780.00, "유청소", "010-3333-4444", "yoo@youth.kr"),
            ("아산노인복지관", "충청남도 아산시 복지로 50", "노유자시설", "2011-03-25", 4320.25, "노복지", "010-4444-5555", "noh@welfare.kr"),
            ("온양초등학교", "충청남도 아산시 교육로 300", "교육연구시설", "2007-02-15", 7890.50, "김교육", "010-5555-6666", "kim@edu.kr"),
            ("아산버스터미널", "충청남도 아산시 터미널로 88", "운수시설", "2006-06-30", 3450.00, "이운수", "010-6666-7777", "lee@bus.kr"),
            ("아산농협 본점", "충청남도 아산시 농협로 123", "업무시설", "2017-09-10", 5670.75, "박농협", "010-7777-8888", "park@nonghyup.kr"),
            ("아산창고물류센터", "충청남도 아산시 물류로 999", "창고시설", "2020-01-20", 45670.00, "정물류", "010-8888-9999", "jung@logistics.kr"),
            ("아산시 보건소", "충청남도 아산시 보건로 10", "의료시설", "2008-04-15", 3210.50, "최보건", "010-9999-0000", "choi@health.kr"),
            ("배방읍사무소", "충청남도 아산시 배방읍 배방로 75", "업무시설", "2013-11-05", 2890.25, "배행정", "010-0000-1111", "bae@asan.kr"),
            ("탕정면사무소", "충청남도 아산시 탕정면 탕정로 20", "업무시설", "2014-12-20", 2560.00, "탕행정", "010-2222-3333", "tang@asan.kr")
        ]

        # Write sample data starting from row 3
        for idx, data in enumerate(sample_buildings, 3):
            for col, value in enumerate(data, 1):
                cell = ws.cell(row=idx, column=col, value=value)
                cell.border = self.border
                if col in [4]:  # Date column
                    cell.alignment = Alignment(horizontal="center")
                elif col in [5]:  # Number column
                    cell.alignment = Alignment(horizontal="right")
                    cell.number_format = '#,##0.00'

        # Auto-fit columns
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        wb.save(output_path)
        print(f"Sample data template created: {output_path}")

def create_templates():
    """Create both basic template and sample data template"""
    creator = ExcelTemplateCreator()

    # Ensure templates directory exists
    os.makedirs("data/templates", exist_ok=True)

    # Create basic template
    basic_path = "data/templates/건물정보_기본템플릿.xlsx"
    creator.create_basic_template(basic_path)

    # Create sample data template
    sample_path = "data/templates/건물정보_샘플데이터.xlsx"
    creator.create_sample_data(sample_path)

    return basic_path, sample_path

if __name__ == "__main__":
    create_templates()