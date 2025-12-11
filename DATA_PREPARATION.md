# Data Preparation Guide

## Sample Data Overview

The system includes pre-prepared sample data for:
- **26 Classrooms** across different departments
- **20 Exam Sessions** (5 days × 4 shifts per day)

## Loading Sample Data

### Method 1: Via Web Interface (Recommended)
1. Start the Flask application:
   ```bash
   python app.py
   ```
2. Open browser: `http://localhost:5000`
3. Click **"Load Sample Data"** button on the dashboard
4. Confirm the action
5. Sample data will be loaded automatically

### Method 2: Via Direct URL
1. Start the Flask application
2. Navigate to: `http://localhost:5000/load-sample-data`
3. Data will be loaded and you'll be redirected to dashboard

### Method 3: Programmatically
```python
from app import app, data_store
from sample_data import load_sample_data_to_app

with app.app_context():
    result = load_sample_data_to_app()
    print(f"Loaded: {result}")
```

## Sample Classrooms

The sample includes 26 classrooms:

### Computer Science (6 rooms)
- CS-101 (Capacity: 50)
- CS-102 (Capacity: 80)
- CS-201 (Capacity: 30)
- CS-202 (Capacity: 60)
- CS-301 (Capacity: 40)
- CS-302 (Capacity: 70)

### Agriculture (8 rooms)
- AGRI-CR-101 (Capacity: 24)
- AGRI-CR-102 (Capacity: 27)
- AGRI-CR-103 (Capacity: 28)
- AGRI-CR-104 (Capacity: 25)
- AGRI-CR-201 (Capacity: 18)
- AGRI-CR-202 (Capacity: 21)
- AGRI-CR-203 (Capacity: 24)
- AGRI-CR-204 (Capacity: 18)

### Other Departments (12 rooms)
- Mechanical Engineering (2)
- Electronics (2)
- Civil Engineering (2)
- Pharmacy (2)
- School of Management (2)
- Law (2)

## Sample Exam Sessions

The sample includes 20 exam sessions covering:
- **5 days** of exams (Monday to Friday)
- **4 shifts per day**:
  - Shift 1: 9:30 AM - 11:00 AM
  - Shift 2: 11:30 AM - 1:00 PM
  - Shift 3: 1:30 PM - 3:00 PM
  - Shift 4: 3:30 PM - 5:00 PM

### Example Session Structure
Each session includes:
- Exam date
- Shift number and time
- Exam type (End Sem)
- Multiple classrooms with:
  - Room number
  - Course name
  - Class strength

### Sample Courses Included
- Data Structures (45 students)
- Algorithms (75 students)
- Database Systems (28 students)
- Operating Systems (55 students)
- Computer Networks (38 students)
- Thermodynamics (42 students)
- Digital Electronics (32 students)
- Software Engineering (65 students)
- Machine Design (52 students)
- Structural Analysis (48 students)
- Pharmaceutical Chemistry (28 students)
- Business Management (38 students)
- Constitutional Law (23 students)
- And more...

## Customizing Sample Data

### Modify Start Date
Edit `sample_data.py`:
```python
START_DATE = date(2025, 12, 15)  # Change this date
```

### Add More Classrooms
Edit `SAMPLE_CLASSROOMS` list in `sample_data.py`:
```python
SAMPLE_CLASSROOMS.append({
    'room_number': 'NEW-101',
    'capacity': 50,
    'building': 'New Building'
})
```

### Add More Sessions
Edit `SAMPLE_EXAM_SESSIONS` list in `sample_data.py`:
```python
SAMPLE_EXAM_SESSIONS.append({
    'exam_date': '2025-12-20',
    'shift_number': 1,
    'shift_time': '9:30 AM - 11:00 AM',
    'exam_type': 'Mid Sem',
    'classrooms': [
        {'room_number': 'CS-101', 'course': 'Python Programming', 'strength': 30}
    ]
})
```

## JSON Export Files

The system also generates JSON files:
- `sample_classrooms.json` - All classroom data
- `sample_exam_sessions.json` - All exam session data

You can:
1. View these files to understand the data structure
2. Modify them and import manually
3. Use them as templates for your own data

## Next Steps After Loading

1. **Add Faculties**: Import from CSV or add manually
2. **Review Sessions**: Check exam sessions are correct
3. **Add Leaves**: Add any leave requests
4. **Generate Allocations**: Click "Generate Allocations"
5. **Export Results**: Export to PDF or Excel

## Data Validation

After loading sample data, verify:
- ✅ All classrooms appear in "Classrooms" page
- ✅ All exam sessions appear in "Exam Sessions" page
- ✅ Session dates are correct
- ✅ Classroom assignments are correct
- ✅ Class strengths are appropriate

## Troubleshooting

### "No data loaded"
- Check if Flask app is running
- Verify `sample_data.py` is in the same directory
- Check browser console for errors

### "Duplicate data"
- The system prevents duplicates
- Existing data won't be overwritten
- Only new data will be added

### "Wrong dates"
- Modify `START_DATE` in `sample_data.py`
- Re-run the load process
- Or manually edit sessions via web interface

## Manual Data Entry Alternative

If you prefer manual entry:
1. Use the web interface forms
2. Add classrooms one by one
3. Create exam sessions manually
4. This gives you full control over the data

---

**Note**: Sample data is designed for testing and demonstration. Adjust dates, rooms, and courses to match your actual exam schedule.

