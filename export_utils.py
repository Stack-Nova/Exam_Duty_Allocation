"""
Export Utilities - PDF and Excel export functionality
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime
import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from collections import defaultdict


class ExportUtils:
    """Utility class for exporting allocations to PDF and Excel"""
    
    def export_to_pdf(self, allocations: list, faculties: list = None) -> io.BytesIO:
        """Export allocations to PDF using reportlab"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=1  # Center
        )
        title = Paragraph("Exam Duty Allocation Report", title_style)
        story.append(title)
        story.append(Spacer(1, 0.2*inch))
        
        # Summary
        successful = sum(1 for a in allocations if a.get('status') == 'success')
        failed = len(allocations) - successful
        summary_text = f"<b>Total Allocations:</b> {len(allocations)} | "
        summary_text += f"<b>Successful:</b> {successful} | "
        summary_text += f"<b>Failed:</b> {failed}"
        summary = Paragraph(summary_text, styles['Normal'])
        story.append(summary)
        story.append(Spacer(1, 0.3*inch))
        
        # Group by date
        by_date = {}
        for allocation in allocations:
            date_key = allocation['exam_date']
            if date_key not in by_date:
                by_date[date_key] = {}
            
            shift = allocation['shift_number']
            if shift not in by_date[date_key]:
                by_date[date_key][shift] = []
            
            by_date[date_key][shift].append(allocation)
        
        # Create tables for each date
        for exam_date in sorted(by_date.keys()):
            date_obj = datetime.fromisoformat(exam_date).date()
            date_header = Paragraph(
                f"<b>Date: {date_obj.strftime('%B %d, %Y')}</b>",
                styles['Heading2']
            )
            story.append(date_header)
            story.append(Spacer(1, 0.2*inch))
            
            for shift_num in sorted(by_date[exam_date].keys()):
                shift_allocations = by_date[exam_date][shift_num]
                
                # Shift header
                shift_header = Paragraph(
                    f"<b>Shift {shift_num}</b>",
                    styles['Heading3']
                )
                story.append(shift_header)
                story.append(Spacer(1, 0.1*inch))
                
                # Create table
                table_data = [['Room', 'Course', 'Strength', 'Faculty Assigned']]
                
                for alloc in shift_allocations:
                    if alloc.get('status') == 'success':
                        faculty_names = ', '.join([
                            f['name'] for f in alloc.get('allocated_faculties', [])
                        ])
                        table_data.append([
                            alloc.get('room_number', ''),
                            alloc.get('course', ''),
                            str(alloc.get('class_strength', '')),
                            faculty_names
                        ])
                    else:
                        table_data.append([
                            alloc.get('room_number', ''),
                            alloc.get('course', ''),
                            str(alloc.get('class_strength', '')),
                            f"ERROR: {alloc.get('error', 'Unknown error')}"
                        ])
                
                # Create table
                table = Table(table_data, colWidths=[1.2*inch, 2*inch, 0.8*inch, 3*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3f51b5')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ]))
                
                story.append(table)
                story.append(Spacer(1, 0.2*inch))
            
            story.append(PageBreak())
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def export_to_excel(self, allocations: list, faculties: list = None) -> io.BytesIO:
        """Export allocations to Excel using openpyxl"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Allocations"
        
        # Header style
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Write headers
        headers = ['Date', 'Shift', 'Room', 'Course', 'Class Strength', 
                  'Exam Type', 'Faculty 1', 'Faculty 2', 'Faculty 3', 'Status']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = border
        
        # Write data
        row_num = 2
        for allocation in allocations:
            exam_date = datetime.fromisoformat(allocation['exam_date']).date()
            allocated_faculties = allocation.get('allocated_faculties', [])
            
            # Prepare faculty names
            faculty_names = [''] * 3
            for i, faculty in enumerate(allocated_faculties[:3]):
                faculty_names[i] = f"{faculty['name']} ({faculty['faculty_id']})"
            
            row_data = [
                exam_date.strftime('%Y-%m-%d'),
                allocation.get('shift_number', ''),
                allocation.get('room_number', ''),
                allocation.get('course', ''),
                allocation.get('class_strength', ''),
                allocation.get('exam_type', ''),
                faculty_names[0],
                faculty_names[1],
                faculty_names[2],
                allocation.get('status', '')
            ]
            
            for col_num, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_num, column=col_num)
                cell.value = value
                cell.border = border
                cell.alignment = Alignment(horizontal='left', vertical='center')
                
                # Color code status
                if allocation.get('status') == 'success':
                    cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                elif allocation.get('status') == 'failed':
                    cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            
            row_num += 1
        
        # Auto-adjust column widths
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width
        
        # Freeze header row
        ws.freeze_panes = 'A2'
        
        # Save to buffer
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer
    
    def export_faculty_matrix_to_pdf(self, allocations: list, faculties: list = None) -> io.BytesIO:
        """Export faculty allocation matrix to PDF"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, landscape=True)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=20,
            alignment=1
        )
        title = Paragraph("Faculty Duty Allocation Matrix", title_style)
        story.append(title)
        story.append(Spacer(1, 0.2*inch))
        
        # Build matrix data
        # Get all unique date-shift combinations
        date_shift_combos = set()
        faculty_allocations = defaultdict(dict)  # {faculty_id: {(date, shift): room_number}}
        
        for allocation in allocations:
            if allocation.get('status') != 'success':
                continue
            
            exam_date = allocation['exam_date']
            shift_number = allocation['shift_number']
            date_shift_key = (exam_date, shift_number)
            date_shift_combos.add(date_shift_key)
            
            for faculty in allocation.get('allocated_faculties', []):
                faculty_id = faculty['faculty_id']
                faculty_allocations[faculty_id][date_shift_key] = allocation.get('room_number', '')
        
        # Sort date-shift combinations
        sorted_date_shifts = sorted(date_shift_combos, key=lambda x: (x[0], x[1]))
        
        # Get all faculty (from allocations or provided list)
        all_faculty_ids = set(faculty_allocations.keys())
        if faculties:
            all_faculty_ids.update(f['faculty_id'] for f in faculties)
        
        # Build table data
        table_data = [['Faculty Name', 'Faculty ID'] + 
                     [f"{ds[0]}\nShift {ds[1]}" for ds in sorted_date_shifts]]
        
        # Sort faculty by name for better readability
        faculty_list = []
        for faculty_id in all_faculty_ids:
            if faculties:
                faculty_info = next((f for f in faculties if f['faculty_id'] == faculty_id), None)
                if faculty_info:
                    faculty_list.append((faculty_info['name'], faculty_id))
                else:
                    faculty_list.append((faculty_id, faculty_id))
            else:
                faculty_list.append((faculty_id, faculty_id))
        
        faculty_list.sort(key=lambda x: x[0])
        
        for faculty_name, faculty_id in faculty_list:
            row = [faculty_name, faculty_id]
            for date_shift in sorted_date_shifts:
                if date_shift in faculty_allocations[faculty_id]:
                    row.append('1')
                else:
                    row.append('')
            table_data.append(row)
        
        # Create table
        col_widths = [2*inch, 1*inch] + [0.8*inch] * len(sorted_date_shifts)
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3f51b5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        story.append(table)
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def export_faculty_matrix_to_excel(self, allocations: list, faculties: list = None) -> io.BytesIO:
        """Export faculty allocation matrix to Excel"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Faculty Matrix"
        
        # Header style
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=10)
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        center_alignment = Alignment(horizontal='center', vertical='center')
        
        # Build matrix data
        date_shift_combos = set()
        faculty_allocations = defaultdict(dict)
        
        for allocation in allocations:
            if allocation.get('status') != 'success':
                continue
            
            exam_date = allocation['exam_date']
            shift_number = allocation['shift_number']
            date_shift_key = (exam_date, shift_number)
            date_shift_combos.add(date_shift_key)
            
            for faculty in allocation.get('allocated_faculties', []):
                faculty_id = faculty['faculty_id']
                faculty_allocations[faculty_id][date_shift_key] = allocation.get('room_number', '')
        
        sorted_date_shifts = sorted(date_shift_combos, key=lambda x: (x[0], x[1]))
        
        all_faculty_ids = set(faculty_allocations.keys())
        if faculties:
            all_faculty_ids.update(f['faculty_id'] for f in faculties)
        
        # Build faculty list with names
        faculty_list = []
        for faculty_id in all_faculty_ids:
            if faculties:
                faculty_info = next((f for f in faculties if f['faculty_id'] == faculty_id), None)
                if faculty_info:
                    faculty_list.append((faculty_info['name'], faculty_id))
                else:
                    faculty_list.append((faculty_id, faculty_id))
            else:
                faculty_list.append((faculty_id, faculty_id))
        
        faculty_list.sort(key=lambda x: x[0])
        
        # Write headers
        headers = ['Faculty Name', 'Faculty ID'] + [f"{ds[0]} Shift {ds[1]}" for ds in sorted_date_shifts]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_alignment
            cell.border = border
        
        # Write data
        row_num = 2
        for faculty_name, faculty_id in faculty_list:
            # Faculty name
            cell = ws.cell(row=row_num, column=1)
            cell.value = faculty_name
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center')
            
            # Faculty ID
            cell = ws.cell(row=row_num, column=2)
            cell.value = faculty_id
            cell.border = border
            cell.alignment = center_alignment
            
            # Allocation matrix
            col_num = 3
            for date_shift in sorted_date_shifts:
                cell = ws.cell(row=row_num, column=col_num)
                if date_shift in faculty_allocations[faculty_id]:
                    cell.value = 1
                    cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                else:
                    cell.value = ''
                cell.border = border
                cell.alignment = center_alignment
                col_num += 1
            
            row_num += 1
        
        # Auto-adjust column widths
        ws.column_dimensions['A'].width = 30  # Faculty Name
        ws.column_dimensions['B'].width = 15  # Faculty ID
        for col_num in range(3, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_num)].width = 12
        
        # Freeze header row and first two columns
        ws.freeze_panes = 'C2'
        
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer

