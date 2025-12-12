"""
Generate Contradiction Matrix Excel File
"""

import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def create_contradiction_matrix():
    # Load contradictions
    with open('contradictions_manual.json', 'r', encoding='utf-8') as f:
        contradictions = json.load(f)
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Contradiction Matrix"
    
    # Define styles
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=12)
    
    critical_fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
    moderate_fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    minor_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
    
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Define headers
    headers = [
        "ID",
        "Type",
        "Severity",
        "Statement 1",
        "Location 1",
        "Statement 2",
        "Location 2",
        "Description",
        "Proposed Resolution",
        "Confidence (%)",
        "Requires Human Judgment"
    ]
    
    # Write headers
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border
    
    # Write data
    for row_idx, contradiction in enumerate(contradictions, 2):
        ws.cell(row=row_idx, column=1, value=contradiction['id']).border = border
        ws.cell(row=row_idx, column=2, value=contradiction['type']).border = border
        
        severity_cell = ws.cell(row=row_idx, column=3, value=contradiction['severity'])
        severity_cell.border = border
        
        # Apply severity color
        if contradiction['severity'] == "Critical":
            severity_cell.fill = critical_fill
            severity_cell.font = Font(color="FFFFFF", bold=True)
        elif contradiction['severity'] == "Moderate":
            severity_cell.fill = moderate_fill
            severity_cell.font = Font(bold=True)
        else:
            severity_cell.fill = minor_fill
        
        ws.cell(row=row_idx, column=4, value=contradiction['statement1']).border = border
        ws.cell(row=row_idx, column=5, value=contradiction['location1']).border = border
        ws.cell(row=row_idx, column=6, value=contradiction['statement2']).border = border
        ws.cell(row=row_idx, column=7, value=contradiction['location2']).border = border
        ws.cell(row=row_idx, column=8, value=contradiction['description']).border = border
        ws.cell(row=row_idx, column=9, value=contradiction['proposed_resolution']).border = border
        ws.cell(row=row_idx, column=10, value=contradiction['confidence']).border = border
        ws.cell(row=row_idx, column=11, value="Yes" if contradiction['requires_human_judgment'] else "No").border = border
        
        # Apply wrap text and alignment
        for col in range(1, 12):
            cell = ws.cell(row=row_idx, column=col)
            cell.alignment = Alignment(wrap_text=True, vertical='top')
    
    # Set column widths
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 12
    ws.column_dimensions['D'].width = 50
    ws.column_dimensions['E'].width = 20
    ws.column_dimensions['F'].width = 50
    ws.column_dimensions['G'].width = 20
    ws.column_dimensions['H'].width = 50
    ws.column_dimensions['I'].width = 50
    ws.column_dimensions['J'].width = 12
    ws.column_dimensions['K'].width = 15
    
    # Set row height for header
    ws.row_dimensions[1].height = 30
    
    # Add summary sheet
    summary = wb.create_sheet("Summary Statistics")
    
    # Summary header
    summary['A1'] = "CONTRADICTION DETECTION SUMMARY"
    summary['A1'].font = Font(bold=True, size=14)
    summary.merge_cells('A1:B1')
    
    # Statistics
    total = len(contradictions)
    critical = len([c for c in contradictions if c['severity'] == 'Critical'])
    moderate = len([c for c in contradictions if c['severity'] == 'Moderate'])
    minor = len([c for c in contradictions if c['severity'] == 'Minor'])
    human_judgment = len([c for c in contradictions if c['requires_human_judgment']])
    
    summary['A3'] = "Total Contradictions:"
    summary['B3'] = total
    summary['A4'] = "Critical Severity:"
    summary['B4'] = critical
    summary['A5'] = "Moderate Severity:"
    summary['B5'] = moderate
    summary['A6'] = "Minor Severity:"
    summary['B6'] = minor
    summary['A7'] = "Requires Human Judgment:"
    summary['B7'] = human_judgment
    
    # Type breakdown
    summary['A9'] = "BY TYPE:"
    summary['A9'].font = Font(bold=True)
    
    type_counts = {}
    for c in contradictions:
        type_name = c['type']
        type_counts[type_name] = type_counts.get(type_name, 0) + 1
    
    row = 10
    for type_name, count in sorted(type_counts.items()):
        summary[f'A{row}'] = type_name
        summary[f'B{row}'] = count
        row += 1
    
    # Format summary
    for row in range(3, row):
        summary[f'A{row}'].font = Font(bold=True)
        summary[f'A{row}'].alignment = Alignment(horizontal='left')
        summary[f'B{row}'].alignment = Alignment(horizontal='left')
    
    summary.column_dimensions['A'].width = 30
    summary.column_dimensions['B'].width = 15
    
    # Save workbook
    wb.save('contradiction_matrix.xlsx')
    print("✅ Created contradiction_matrix.xlsx")

if __name__ == "__main__":
    create_contradiction_matrix()
