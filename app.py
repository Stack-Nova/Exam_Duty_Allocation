"""
Flask Application - Exam Duty Allocation System
Production-quality Flask app with in-memory data storage
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
from datetime import datetime, date
import json
import io
from allocation_engine import AllocationEngine
from export_utils import ExportUtils

app = Flask(__name__)
app.secret_key = 'exam-duty-allocation-secret-key-2025'  # Change in production!

# In-memory data storage
data_store = {
    'faculties': [],
    'classrooms': [],
    'exam_sessions': [],
    'leave_requests': [],
    'allocations': []
}

# Initialize engines
allocation_engine = AllocationEngine()
export_utils = ExportUtils()


@app.route('/')
def index():
    """Home page with dashboard"""
    stats = {
        'total_faculties': len(data_store['faculties']),
        'total_classrooms': len(data_store['classrooms']),
        'total_sessions': len(data_store['exam_sessions']),
        'total_leaves': len(data_store['leave_requests']),
        'total_allocations': len(data_store['allocations'])
    }
    return render_template('index.html', stats=stats)


@app.route('/faculties', methods=['GET', 'POST'])
def manage_faculties():
    """Manage faculty list"""
    if request.method == 'POST':
        if request.form.get('action') == 'add':
            faculty = {
                'faculty_id': request.form.get('faculty_id', '').strip(),
                'name': request.form.get('name', '').strip(),
                'gender': request.form.get('gender', '').strip(),
                'department': request.form.get('department', '').strip(),
                'designation': request.form.get('designation', '').strip()
            }
            
            # Validate
            if not all([faculty['faculty_id'], faculty['name'], faculty['gender'], faculty['designation']]):
                flash('Please fill all required fields', 'error')
                return redirect(url_for('manage_faculties'))
            
            # Check duplicate ID
            if any(f['faculty_id'] == faculty['faculty_id'] for f in data_store['faculties']):
                flash('Faculty ID already exists', 'error')
                return redirect(url_for('manage_faculties'))
            
            data_store['faculties'].append(faculty)
            flash('Faculty added successfully', 'success')
        
        elif request.form.get('action') == 'delete':
            faculty_id = request.form.get('faculty_id')
            data_store['faculties'] = [f for f in data_store['faculties'] if f['faculty_id'] != faculty_id]
            flash('Faculty deleted successfully', 'success')
        
        elif request.form.get('action') == 'import':
            # Handle CSV import
            if 'file' in request.files:
                file = request.files['file']
                if file.filename.endswith('.csv'):
                    try:
                        import csv
                        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
                        csv_reader = csv.DictReader(stream)
                        imported = 0
                        for row in csv_reader:
                            faculty = {
                                'faculty_id': row.get('FacultyID', '').strip(),
                                'name': row.get('Name', '').strip(),
                                'gender': row.get('Gender', '').strip(),
                                'department': row.get('Department', '').strip(),
                                'designation': row.get('Designation', '').strip()
                            }
                            if faculty['faculty_id'] and not any(f['faculty_id'] == faculty['faculty_id'] 
                                                                  for f in data_store['faculties']):
                                data_store['faculties'].append(faculty)
                                imported += 1
                        flash(f'Imported {imported} faculties', 'success')
                    except Exception as e:
                        flash(f'Import error: {str(e)}', 'error')
    
    return render_template('faculties.html', faculties=data_store['faculties'])


@app.route('/classrooms', methods=['GET', 'POST'])
def manage_classrooms():
    """Manage classroom list"""
    if request.method == 'POST':
        if request.form.get('action') == 'add':
            classroom = {
                'room_number': request.form.get('room_number', '').strip(),
                'capacity': int(request.form.get('capacity', 0) or 0),
                'building': request.form.get('building', '').strip()
            }
            
            if not classroom['room_number']:
                flash('Room number is required', 'error')
                return redirect(url_for('manage_classrooms'))
            
            if any(c['room_number'] == classroom['room_number'] for c in data_store['classrooms']):
                flash('Room number already exists', 'error')
                return redirect(url_for('manage_classrooms'))
            
            data_store['classrooms'].append(classroom)
            flash('Classroom added successfully', 'success')
        
        elif request.form.get('action') == 'delete':
            room_number = request.form.get('room_number')
            data_store['classrooms'] = [c for c in data_store['classrooms'] 
                                       if c['room_number'] != room_number]
            flash('Classroom deleted successfully', 'success')
        
        elif request.form.get('action') == 'import':
            # Handle CSV import
            if 'file' in request.files:
                file = request.files['file']
                if file.filename.endswith('.csv'):
                    try:
                        import csv
                        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
                        csv_reader = csv.DictReader(stream)
                        imported = 0
                        for row in csv_reader:
                            classroom = {
                                'room_number': row.get('Room Number', row.get('room_number', '')).strip(),
                                'capacity': int(row.get('Capacity', row.get('capacity', 0)) or 0),
                                'building': row.get('Building', row.get('building', '')).strip()
                            }
                            if classroom['room_number'] and not any(
                                c['room_number'] == classroom['room_number'] 
                                for c in data_store['classrooms']):
                                data_store['classrooms'].append(classroom)
                                imported += 1
                        flash(f'Imported {imported} classrooms', 'success')
                    except Exception as e:
                        flash(f'Import error: {str(e)}', 'error')
                elif file.filename.endswith('.json'):
                    try:
                        data = json.loads(file.stream.read().decode("UTF8"))
                        if isinstance(data, list):
                            imported = 0
                            for item in data:
                                classroom = {
                                    'room_number': item.get('room_number', '').strip(),
                                    'capacity': int(item.get('capacity', 0) or 0),
                                    'building': item.get('building', '').strip()
                                }
                                if classroom['room_number'] and not any(
                                    c['room_number'] == classroom['room_number'] 
                                    for c in data_store['classrooms']):
                                    data_store['classrooms'].append(classroom)
                                    imported += 1
                            flash(f'Imported {imported} classrooms from JSON', 'success')
                        else:
                            flash('JSON file must contain an array of classrooms', 'error')
                    except Exception as e:
                        flash(f'JSON import error: {str(e)}', 'error')
    
    return render_template('classrooms.html', classrooms=data_store['classrooms'])


@app.route('/exam_sessions', methods=['GET', 'POST'])
def manage_exam_sessions():
    """Manage exam sessions"""
    if request.method == 'POST':
        if request.form.get('action') == 'add':
            try:
                exam_date = datetime.strptime(request.form.get('exam_date'), '%Y-%m-%d').date()
                session = {
                    'session_id': f"SESSION_{len(data_store['exam_sessions']) + 1}",
                    'exam_date': exam_date.isoformat(),
                    'shift_number': int(request.form.get('shift_number')),
                    'shift_time': request.form.get('shift_time', ''),
                    'exam_type': request.form.get('exam_type'),
                    'classrooms': json.loads(request.form.get('classrooms', '[]')),
                    'created_at': datetime.now().isoformat()
                }
                
                data_store['exam_sessions'].append(session)
                flash('Exam session created successfully', 'success')
            except Exception as e:
                flash(f'Error creating session: {str(e)}', 'error')
        
        elif request.form.get('action') == 'delete':
            session_id = request.form.get('session_id')
            data_store['exam_sessions'] = [s for s in data_store['exam_sessions'] 
                                          if s['session_id'] != session_id]
            flash('Session deleted successfully', 'success')
        
        elif request.form.get('action') == 'import':
            # Handle CSV or JSON import
            if 'file' in request.files:
                file = request.files['file']
                if file.filename.endswith('.csv'):
                    try:
                        import csv
                        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
                        csv_reader = csv.DictReader(stream)
                        imported = 0
                        session_counter = len(data_store['exam_sessions']) + 1
                        
                        for row in csv_reader:
                            try:
                                exam_date = datetime.strptime(
                                    row.get('Exam Date', row.get('exam_date', '')), 
                                    '%Y-%m-%d'
                                ).date()
                                
                                session = {
                                    'session_id': f"SESSION_{session_counter}",
                                    'exam_date': exam_date.isoformat(),
                                    'shift_number': int(row.get('Shift Number', row.get('shift_number', 1))),
                                    'shift_time': row.get('Shift Time', row.get('shift_time', '')),
                                    'exam_type': row.get('Exam Type', row.get('exam_type', 'End Sem')),
                                    'classrooms': [],
                                    'created_at': datetime.now().isoformat()
                                }
                                
                                # Parse classrooms (format: "room1:course1:strength1|room2:course2:strength2")
                                classrooms_str = row.get('Classrooms', row.get('classrooms', ''))
                                if classrooms_str:
                                    for cls in classrooms_str.split('|'):
                                        parts = cls.split(':')
                                        if len(parts) >= 2:
                                            session['classrooms'].append({
                                                'room_number': parts[0].strip(),
                                                'course': parts[1].strip(),
                                                'strength': int(parts[2].strip()) if len(parts) > 2 and parts[2].strip() else 0
                                            })
                                
                                data_store['exam_sessions'].append(session)
                                session_counter += 1
                                imported += 1
                            except Exception as e:
                                continue
                        
                        flash(f'Imported {imported} exam sessions from CSV', 'success')
                    except Exception as e:
                        flash(f'CSV import error: {str(e)}', 'error')
                
                elif file.filename.endswith('.json'):
                    try:
                        data = json.loads(file.stream.read().decode("UTF8"))
                        if isinstance(data, list):
                            imported = 0
                            session_counter = len(data_store['exam_sessions']) + 1
                            for item in data:
                                try:
                                    exam_date = datetime.fromisoformat(item.get('exam_date', '')).date()
                                    session = {
                                        'session_id': f"SESSION_{session_counter}",
                                        'exam_date': exam_date.isoformat(),
                                        'shift_number': int(item.get('shift_number', 1)),
                                        'shift_time': item.get('shift_time', ''),
                                        'exam_type': item.get('exam_type', 'End Sem'),
                                        'classrooms': item.get('classrooms', []),
                                        'created_at': datetime.now().isoformat()
                                    }
                                    data_store['exam_sessions'].append(session)
                                    session_counter += 1
                                    imported += 1
                                except Exception as e:
                                    continue
                            flash(f'Imported {imported} exam sessions from JSON', 'success')
                        else:
                            flash('JSON file must contain an array of exam sessions', 'error')
                    except Exception as e:
                        flash(f'JSON import error: {str(e)}', 'error')
    
    return render_template('exam_sessions.html', 
                         sessions=data_store['exam_sessions'],
                         classrooms=data_store['classrooms'])


@app.route('/leaves', methods=['GET', 'POST'])
def manage_leaves():
    """Manage faculty leaves"""
    if request.method == 'POST':
        if request.form.get('action') == 'add':
            try:
                leave_date = datetime.strptime(request.form.get('leave_date'), '%Y-%m-%d').date()
                end_date = request.form.get('end_date')
                
                leave_request = {
                    'leave_id': f"LEAVE_{len(data_store['leave_requests']) + 1}",
                    'faculty_id': request.form.get('faculty_id'),
                    'start_date': leave_date.isoformat(),
                    'end_date': datetime.strptime(end_date, '%Y-%m-%d').date().isoformat() if end_date else leave_date.isoformat(),
                    'shift_number': int(request.form.get('shift_number')) if request.form.get('shift_number') else None,
                    'is_full_day': request.form.get('is_full_day') == 'true',
                    'reason': request.form.get('reason', '').strip()
                }
                
                data_store['leave_requests'].append(leave_request)
                
                # Trigger reallocation if allocations exist
                if data_store['allocations']:
                    reallocate_for_leave(leave_request)
                
                flash('Leave request added and allocations updated', 'success')
            except Exception as e:
                flash(f'Error adding leave: {str(e)}', 'error')
        
        elif request.form.get('action') == 'delete':
            leave_id = request.form.get('leave_id')
            data_store['leave_requests'] = [l for l in data_store['leave_requests'] 
                                           if l['leave_id'] != leave_id]
            flash('Leave request deleted', 'success')
    
    return render_template('leaves.html', 
                         leaves=data_store['leave_requests'],
                         faculties=data_store['faculties'])


@app.route('/allocate', methods=['GET', 'POST'])
def allocate_duties():
    """Generate allocations"""
    if request.method == 'POST':
        if not data_store['faculties']:
            flash('Please add faculty members first', 'error')
            return redirect(url_for('manage_faculties'))
        
        if not data_store['exam_sessions']:
            flash('Please create exam sessions first', 'error')
            return redirect(url_for('manage_exam_sessions'))
        
        try:
            # Generate allocations
            allocations = allocation_engine.generate_allocations(
                faculties=data_store['faculties'],
                exam_sessions=data_store['exam_sessions'],
                classrooms=data_store['classrooms'],
                leave_requests=data_store['leave_requests']
            )
            
            data_store['allocations'] = allocations
            flash(f'Generated {len(allocations)} allocations successfully', 'success')
            return redirect(url_for('view_allocations'))
        
        except Exception as e:
            flash(f'Allocation error: {str(e)}', 'error')
    
    return render_template('allocate.html',
                         faculties_count=len(data_store['faculties']),
                         sessions_count=len(data_store['exam_sessions']))


@app.route('/allocations')
def view_allocations():
    """View generated allocations"""
    if not data_store['allocations']:
        flash('No allocations generated yet. Please generate allocations first.', 'info')
        return redirect(url_for('allocate'))
    
    return render_template('allocations.html', allocations=data_store['allocations'])


@app.route('/export/pdf')
def export_pdf():
    """Export allocations as PDF"""
    if not data_store['allocations']:
        flash('No allocations to export', 'error')
        return redirect(url_for('view_allocations'))
    
    try:
        pdf_buffer = export_utils.export_to_pdf(
            allocations=data_store['allocations'],
            faculties=data_store['faculties']
        )
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'exam_duty_allocations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        )
    except Exception as e:
        flash(f'PDF export error: {str(e)}', 'error')
        return redirect(url_for('view_allocations'))


@app.route('/export/excel')
def export_excel():
    """Export allocations as Excel"""
    if not data_store['allocations']:
        flash('No allocations to export', 'error')
        return redirect(url_for('view_allocations'))
    
    try:
        excel_buffer = export_utils.export_to_excel(
            allocations=data_store['allocations'],
            faculties=data_store['faculties']
        )
        return send_file(
            excel_buffer,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'exam_duty_allocations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        )
    except Exception as e:
        flash(f'Excel export error: {str(e)}', 'error')
        return redirect(url_for('view_allocations'))


@app.route('/export/faculty-matrix-pdf')
def export_faculty_matrix_pdf():
    """Export faculty allocation matrix as PDF"""
    if not data_store['allocations']:
        flash('No allocations to export', 'error')
        return redirect(url_for('view_allocations'))
    
    try:
        pdf_buffer = export_utils.export_faculty_matrix_to_pdf(
            allocations=data_store['allocations'],
            faculties=data_store['faculties']
        )
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'faculty_duty_matrix_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        )
    except Exception as e:
        flash(f'PDF matrix export error: {str(e)}', 'error')
        return redirect(url_for('view_allocations'))


@app.route('/export/faculty-matrix-excel')
def export_faculty_matrix_excel():
    """Export faculty allocation matrix as Excel"""
    if not data_store['allocations']:
        flash('No allocations to export', 'error')
        return redirect(url_for('view_allocations'))
    
    try:
        excel_buffer = export_utils.export_faculty_matrix_to_excel(
            allocations=data_store['allocations'],
            faculties=data_store['faculties']
        )
        return send_file(
            excel_buffer,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'faculty_duty_matrix_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        )
    except Exception as e:
        flash(f'Excel matrix export error: {str(e)}', 'error')
        return redirect(url_for('view_allocations'))


def reallocate_for_leave(leave_request):
    """Reallocate duties when a leave is added"""
    try:
        # Find affected allocations
        affected = []
        for allocation in data_store['allocations']:
            exam_date = datetime.fromisoformat(allocation['exam_date']).date()
            start_date = datetime.fromisoformat(leave_request['start_date']).date()
            end_date = datetime.fromisoformat(leave_request['end_date']).date()
            
            if start_date <= exam_date <= end_date:
                if leave_request['is_full_day'] or allocation['shift_number'] == leave_request['shift_number']:
                    if any(f['faculty_id'] == leave_request['faculty_id'] 
                          for f in allocation['allocated_faculties']):
                        affected.append(allocation)
        
        # Reallocate affected duties
        for allocation in affected:
            # Find other faculty already allocated at same time
            exam_date = datetime.fromisoformat(allocation['exam_date']).date()
            shift_number = allocation['shift_number']
            already_allocated_at_time = set()
            consecutive_shifts = set()
            
            # Check all other allocations at same date/shift
            for other_alloc in data_store['allocations']:
                if (other_alloc.get('status') == 'success' and
                    other_alloc['exam_date'] == allocation['exam_date'] and
                    other_alloc != allocation):
                    other_shift = other_alloc['shift_number']
                    # Same shift - already allocated
                    if other_shift == shift_number:
                        for faculty in other_alloc.get('allocated_faculties', []):
                            already_allocated_at_time.add(faculty['faculty_id'])
                    # Consecutive shifts (previous or next)
                    elif abs(other_shift - shift_number) == 1:
                        for faculty in other_alloc.get('allocated_faculties', []):
                            consecutive_shifts.add(faculty['faculty_id'])
            
            new_allocation = allocation_engine.reallocate_duty(
                allocation=allocation,
                removed_faculty_id=leave_request['faculty_id'],
                faculties=data_store['faculties'],
                leave_requests=data_store['leave_requests'],
                already_allocated=already_allocated_at_time,
                consecutive_shifts=consecutive_shifts
            )
            
            # Update in data store
            idx = next(i for i, a in enumerate(data_store['allocations']) 
                      if a == allocation)
            data_store['allocations'][idx] = new_allocation
    
    except Exception as e:
        print(f"Reallocation error: {str(e)}")


@app.route('/load-sample-data')
def load_sample_data():
    """Load sample classrooms and exam sessions data"""
    try:
        from sample_data import SAMPLE_CLASSROOMS, SAMPLE_EXAM_SESSIONS
        
        # Load classrooms
        classrooms_added = 0
        for classroom in SAMPLE_CLASSROOMS:
            if not any(c['room_number'] == classroom['room_number'] 
                      for c in data_store['classrooms']):
                data_store['classrooms'].append(classroom)
                classrooms_added += 1
        
        # Load exam sessions
        sessions_added = 0
        session_counter = len(data_store['exam_sessions']) + 1
        for session_data in SAMPLE_EXAM_SESSIONS:
            session = {
                'session_id': f"SESSION_{session_counter}",
                'exam_date': session_data['exam_date'],
                'shift_number': session_data['shift_number'],
                'shift_time': session_data['shift_time'],
                'exam_type': session_data['exam_type'],
                'classrooms': session_data['classrooms'],
                'created_at': datetime.now().isoformat()
            }
            data_store['exam_sessions'].append(session)
            session_counter += 1
            sessions_added += 1
        
        flash(f'Sample data loaded: {classrooms_added} classrooms, {sessions_added} exam sessions', 'success')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f'Error loading sample data: {str(e)}', 'error')
        return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

