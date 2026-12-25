"""Builds the blank measurement templates. Usage: python tools/build_roi_templates.py templates"""
import sys, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
out = sys.argv[1]
T = {'Heart_ROI_Template': ['ROI A'], 'Liver_ROI_Template': ['ROI A', 'ROI B', 'ROI C'], 'Liver_Multislice_ROI_Template': ['S8 A', 'S8 B', 'S8 C', 'S9 A', 'S9 B', 'S9 C']}
line = Side(style='thin', color='B9C4C9')
for name, rois in T.items():
    head = ['TE (ms)'] + rois
    open(f'{out}/{name}.csv', 'w', encoding='utf-8-sig', newline='').write(','.join(head) + '\r\n')
    wb = Workbook(); wb.properties.creator = 'Durgesh K. Dwivedi'; wb.properties.created = wb.properties.modified = datetime.datetime(2026, 12, 25); ws = wb.active; ws.title = 'Measurements'
    for c, h in enumerate(head, 1):
        x = ws.cell(1, c, h); x.font = Font(name='Arial', size=11, bold=True, color='FFFFFF'); x.fill = PatternFill('solid', fgColor='12343B'); x.alignment = Alignment(horizontal='center')
        ws.column_dimensions[x.column_letter].width = 13
        for r in range(2, 42):
            y = ws.cell(r, c); y.border = Border(line, line, line, line); y.font = Font(name='Arial', size=11); y.number_format = '0.00' if c == 1 else 'General'
            if c == 1: y.fill = PatternFill('solid', fgColor='F3F6F7')
    ws.freeze_panes = 'B2'; h = wb.create_sheet('How to fill in'); h.column_dimensions['A'].width = 100
    slices = 'Name columns by slice and ROI, such as S8 A for slice 8, ROI A. Change the numbers to your own slices. ' if 'Multislice' in name else ''
    for i, t in enumerate(['How to fill in the Measurements sheet', 'One row per echo. Put the echo time in milliseconds in the first column.', 'Put the mean ROI signal intensity from your MRI workstation in the other columns.', slices + 'Leave unused rows and columns empty.', 'At least 4 echoes are needed. Up to 40 echoes and 18 ROIs can be read.', 'Example of one row: TE 1.20, then ' + ', '.join(['1200', '1300', '1100'][:min(3, len(rois))]) + '. This shows the format only.', 'For the liver, also measure the paraspinal muscle signal at the first echo on each slice. Enter it on the website, in step 3.', 'Do not type patient names in this file.'], 1):
        x = h.cell(i, 1, t); x.font = Font(name='Arial', size=12 if i == 1 else 11, bold=i == 1); x.alignment = Alignment(wrap_text=True, vertical='top')
    wb.save(f'{out}/{name}.xlsx')
