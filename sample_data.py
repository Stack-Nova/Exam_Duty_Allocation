"""
Sample Data Loader - Prepares initial data for classrooms and exam sessions
Run this script to populate sample data into the Flask application
"""

from datetime import date, timedelta
import json

# Sample Classrooms Data
SAMPLE_CLASSROOMS = [
    {'room_number': 'CS-101', 'capacity': 50, 'building': 'Computer Science'},
    {'room_number': 'CS-102', 'capacity': 80, 'building': 'Computer Science'},
    {'room_number': 'CS-201', 'capacity': 30, 'building': 'Computer Science'},
    {'room_number': 'CS-202', 'capacity': 60, 'building': 'Computer Science'},
    {'room_number': 'CS-301', 'capacity': 40, 'building': 'Computer Science'},
    {'room_number': 'CS-302', 'capacity': 70, 'building': 'Computer Science'},
    {'room_number': 'AGRI-CR-101', 'capacity': 24, 'building': 'Agriculture'},
    {'room_number': 'AGRI-CR-102', 'capacity': 27, 'building': 'Agriculture'},
    {'room_number': 'AGRI-CR-103', 'capacity': 28, 'building': 'Agriculture'},
    {'room_number': 'AGRI-CR-104', 'capacity': 25, 'building': 'Agriculture'},
    {'room_number': 'AGRI-CR-201', 'capacity': 18, 'building': 'Agriculture'},
    {'room_number': 'AGRI-CR-202', 'capacity': 21, 'building': 'Agriculture'},
    {'room_number': 'AGRI-CR-203', 'capacity': 24, 'building': 'Agriculture'},
    {'room_number': 'AGRI-CR-204', 'capacity': 18, 'building': 'Agriculture'},
    {'room_number': 'ME-101', 'capacity': 45, 'building': 'Mechanical Engineering'},
    {'room_number': 'ME-102', 'capacity': 55, 'building': 'Mechanical Engineering'},
    {'room_number': 'ECE-101', 'capacity': 35, 'building': 'Electronics'},
    {'room_number': 'ECE-102', 'capacity': 40, 'building': 'Electronics'},
    {'room_number': 'CIVIL-101', 'capacity': 50, 'building': 'Civil Engineering'},
    {'room_number': 'CIVIL-102', 'capacity': 60, 'building': 'Civil Engineering'},
    {'room_number': 'PHARMACY-101', 'capacity': 30, 'building': 'Pharmacy'},
    {'room_number': 'PHARMACY-102', 'capacity': 35, 'building': 'Pharmacy'},
    {'room_number': 'SOM-101', 'capacity': 40, 'building': 'School of Management'},
    {'room_number': 'SOM-102', 'capacity': 50, 'building': 'School of Management'},
    {'room_number': 'LAW-101', 'capacity': 25, 'building': 'Law'},
    {'room_number': 'LAW-102', 'capacity': 30, 'building': 'Law'},
]

# Sample Exam Sessions Data
# Starting from a sample date (you can modify this)
START_DATE = date(2025, 12, 15)  # Change this to your exam start date

SAMPLE_EXAM_SESSIONS = []

# Generate sessions for 5 days, 4 shifts per day
for day in range(5):
    exam_date = START_DATE + timedelta(days=day)
    
    # Skip weekends (optional - remove if exams run on weekends)
    if exam_date.weekday() >= 5:  # Saturday = 5, Sunday = 6
        continue
    
    # Shift 1: 9:30 AM - 11:00 AM
    SAMPLE_EXAM_SESSIONS.append({
        'exam_date': exam_date.isoformat(),
        'shift_number': 1,
        'shift_time': '9:30 AM - 11:00 AM',
        'exam_type': 'End Sem',
        'classrooms': [
            {'room_number': 'CS-101', 'course': 'Data Structures', 'strength': 45},
            {'room_number': 'CS-102', 'course': 'Algorithms', 'strength': 75},
            {'room_number': 'CS-201', 'course': 'Database Systems', 'strength': 28},
            {'room_number': 'AGRI-CR-101', 'course': 'B TECH - I', 'strength': 24},
            {'room_number': 'AGRI-CR-102', 'course': 'B TECH - I', 'strength': 27},
        ]
    })
    
    # Shift 2: 11:30 AM - 1:00 PM
    SAMPLE_EXAM_SESSIONS.append({
        'exam_date': exam_date.isoformat(),
        'shift_number': 2,
        'shift_time': '11:30 AM - 1:00 PM',
        'exam_type': 'End Sem',
        'classrooms': [
            {'room_number': 'CS-202', 'course': 'Operating Systems', 'strength': 55},
            {'room_number': 'CS-301', 'course': 'Computer Networks', 'strength': 38},
            {'room_number': 'ME-101', 'course': 'Thermodynamics', 'strength': 42},
            {'room_number': 'ECE-101', 'course': 'Digital Electronics', 'strength': 32},
        ]
    })
    
    # Shift 3: 1:30 PM - 3:00 PM
    SAMPLE_EXAM_SESSIONS.append({
        'exam_date': exam_date.isoformat(),
        'shift_number': 3,
        'shift_time': '1:30 PM - 3:00 PM',
        'exam_type': 'End Sem',
        'classrooms': [
            {'room_number': 'CS-302', 'course': 'Software Engineering', 'strength': 65},
            {'room_number': 'ME-102', 'course': 'Machine Design', 'strength': 52},
            {'room_number': 'CIVIL-101', 'course': 'Structural Analysis', 'strength': 48},
            {'room_number': 'PHARMACY-101', 'course': 'Pharmaceutical Chemistry', 'strength': 28},
        ]
    })
    
    # Shift 4: 3:30 PM - 5:00 PM
    SAMPLE_EXAM_SESSIONS.append({
        'exam_date': exam_date.isoformat(),
        'shift_number': 4,
        'shift_time': '3:30 PM - 5:00 PM',
        'exam_type': 'End Sem',
        'classrooms': [
            {'room_number': 'AGRI-CR-103', 'course': 'B TECH - VII', 'strength': 28},
            {'room_number': 'AGRI-CR-104', 'course': 'B TECH - VII', 'strength': 25},
            {'room_number': 'SOM-101', 'course': 'Business Management', 'strength': 38},
            {'room_number': 'LAW-101', 'course': 'Constitutional Law', 'strength': 23},
        ]
    })


def load_sample_data_to_app():
    """
    Load sample data directly into the Flask app's data_store
    This function should be called from within the Flask app context
    """
    from app import data_store
    
    # Load classrooms
    print(f"Loading {len(SAMPLE_CLASSROOMS)} classrooms...")
    for classroom in SAMPLE_CLASSROOMS:
        # Check if already exists
        if not any(c['room_number'] == classroom['room_number'] 
                  for c in data_store['classrooms']):
            data_store['classrooms'].append(classroom)
    
    # Load exam sessions
    print(f"Loading {len(SAMPLE_EXAM_SESSIONS)} exam sessions...")
    session_counter = len(data_store['exam_sessions']) + 1
    for session_data in SAMPLE_EXAM_SESSIONS:
        session = {
            'session_id': f"SESSION_{session_counter}",
            'exam_date': session_data['exam_date'],
            'shift_number': session_data['shift_number'],
            'shift_time': session_data['shift_time'],
            'exam_type': session_data['exam_type'],
            'classrooms': session_data['classrooms'],
            'created_at': date.today().isoformat()
        }
        data_store['exam_sessions'].append(session)
        session_counter += 1
    
    print("Sample data loaded successfully!")
    return {
        'classrooms_loaded': len(SAMPLE_CLASSROOMS),
        'sessions_loaded': len(SAMPLE_EXAM_SESSIONS)
    }


def export_to_json():
    """Export sample data to JSON files for manual import"""
    with open('sample_classrooms.json', 'w') as f:
        json.dump(SAMPLE_CLASSROOMS, f, indent=2)
    
    with open('sample_exam_sessions.json', 'w') as f:
        json.dump(SAMPLE_EXAM_SESSIONS, f, indent=2)
    
    print("Sample data exported to JSON files:")
    print("  - sample_classrooms.json")
    print("  - sample_exam_sessions.json")


if __name__ == '__main__':
    # Export to JSON files
    export_to_json()
    
    print("\n" + "="*60)
    print("Sample Data Prepared!")
    print("="*60)
    print(f"\nClassrooms: {len(SAMPLE_CLASSROOMS)}")
    print(f"Exam Sessions: {len(SAMPLE_EXAM_SESSIONS)}")
    print("\nTo load this data into your Flask app:")
    print("1. Use the Flask route /load-sample-data")
    print("2. Or import this module and call load_sample_data_to_app()")
    print("3. Or manually add data through the web interface")

