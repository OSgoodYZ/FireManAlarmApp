"""
Create proper sample Excel file for testing
"""
import openpyxl
from datetime import date

# Create workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "건물정보"

# Create headers (row 1)
headers = ["건물명", "건물주소", "건축물용도", "건축사용승인일", "연면적(m²)", "관계인명", "관계인연락처", "관계인이메일"]
for col, header in enumerate(headers, 1):
    ws.cell(row=1, column=col, value=header)

# Sample buildings data - Korean names and addresses
sample_data = [
    ["아산시청 본관", "충청남도 아산시 번영로 224번길 20", "업무시설", date(2015, 3, 15), 12543.50, "김철수", "010-1234-5678", "kim@asan.go.kr"],
    ["아산시립중앙도서관", "충청남도 아산시 시민로 456", "교육연구시설", date(2018, 6, 20), 8765.25, "이영희", "010-2345-6789", "lee@library.kr"],
    ["온양온천역", "충청남도 아산시 온천대로 1155", "운수시설", date(2008, 11, 10), 4532.00, "박민수", "010-3456-7890", "park@korail.com"],
    ["아산충무병원", "충청남도 아산시 의료원로 100", "의료시설", date(2012, 4, 25), 28450.75, "최의사", "010-4567-8901", "choi@hospital.kr"],
    ["현대자동차 아산공장", "충청남도 아산시 인주면 인주산단로 123", "공장", date(2005, 9, 30), 156780.00, "정현대", "010-5678-9012", "jung@hyundai.com"],
    ["롯데마트 아산점", "충청남도 아산시 번영로 225", "판매시설", date(2010, 12, 15), 18920.50, "김상인", "010-6789-0123", "kim@lotte.com"],
    ["아산시민체육관", "충청남도 아산시 체육관로 15", "운동시설", date(2013, 7, 20), 9870.25, "이체육", "010-7890-1234", "lee@sports.kr"],
    ["아산소방서", "충청남도 아산시 소방로 119", "업무시설", date(2009, 2, 28), 5420.00, "박소방", "010-8901-2345", "park@119.kr"],
    ["아산문화예술회관", "충청남도 아산시 문화로 77", "문화 및 집회시설", date(2016, 10, 10), 11250.75, "최문화", "010-9012-3456", "choi@culture.kr"],
    ["그린아파트 101동", "충청남도 아산시 배방읍 북수로 101", "공동주택", date(2019, 5, 15), 8540.50, "강관리", "010-1111-2222", "kang@green.kr"],
    ["그린아파트 102동", "충청남도 아산시 배방읍 북수로 102", "공동주택", date(2019, 5, 15), 8540.50, "강관리", "010-1111-2222", "kang@green.kr"],
    ["아산청소년문화센터", "충청남도 아산시 청소년로 200", "수련시설", date(2014, 8, 30), 6780.00, "유청년", "010-3333-4444", "yoo@youth.kr"],
    ["아산노인종합복지관", "충청남도 아산시 복지로 50", "노유자시설", date(2011, 3, 25), 4320.25, "노복지", "010-4444-5555", "noh@welfare.kr"],
    ["온양초등학교", "충청남도 아산시 온천대로 1357", "교육연구시설", date(2007, 2, 15), 7890.50, "김교육", "010-5555-6666", "kim@edu.kr"],
    ["아산시외버스터미널", "충청남도 아산시 터미널로 88", "운수시설", date(2006, 6, 30), 3450.00, "이운수", "010-6666-7777", "lee@bus.kr"],
    ["농협은행 아산시지부", "충청남도 아산시 농협로 123", "업무시설", date(2017, 9, 10), 5670.75, "박농협", "010-7777-8888", "park@nh.kr"],
    ["아산물류센터", "충청남도 아산시 둔포면 아산밸리로 999", "창고시설", date(2020, 1, 20), 45670.00, "정물류", "010-8888-9999", "jung@logistics.kr"],
    ["아산시보건소", "충청남도 아산시 번영로224번길 16", "의료시설", date(2008, 4, 15), 3210.50, "최보건", "010-9999-0000", "choi@health.kr"],
    ["배방읍행정복지센터", "충청남도 아산시 배방읍 배방로 75", "업무시설", date(2013, 11, 5), 2890.25, "배행정", "010-0000-1111", "bae@asan.kr"],
    ["탕정면행정복지센터", "충청남도 아산시 탕정면 탕정로 20", "업무시설", date(2014, 12, 20), 2560.00, "탕행정", "010-2222-3333", "tang@asan.kr"]
]

# Write sample data
for row_idx, data in enumerate(sample_data, 2):
    for col_idx, value in enumerate(data, 1):
        ws.cell(row=row_idx, column=col_idx, value=value)

# Auto-adjust column widths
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

# Save the file
output_path = "data/templates/building_data_sample.xlsx"
wb.save(output_path)
print(f"Sample Excel file created: {output_path}")
print(f"Total rows: {len(sample_data)} buildings")