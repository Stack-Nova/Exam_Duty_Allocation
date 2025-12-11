# Exam Duty Allocation System - Flask Application

A production-quality Flask web application for automatically allocating faculty members to exam duties based on multiple constraints.

## Features

✅ **Automated Allocation**: One-click generation of complete duty roster  
✅ **Constraint Compliance**: Automatic validation of all business rules  
✅ **Leave Integration**: Seamless handling of leave requests  
✅ **Reallocation**: Automatic reassignment when leaves are added  
✅ **Randomization**: Fair distribution while respecting constraints  
✅ **Export**: PDF and Excel export functionality  
✅ **In-Memory Storage**: No database required - uses Python data structures  

## Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Run the application**:
```bash
python app.py
```

3. **Access the application**:
Open your browser and navigate to `http://localhost:5000`

## Project Structure

```
EXAM/
├── app.py                  # Main Flask application
├── allocation_engine.py     # Core allocation algorithm
├── export_utils.py          # PDF and Excel export utilities
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── templates/              # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── faculties.html
│   ├── classrooms.html
│   ├── exam_sessions.html
│   ├── leaves.html
│   ├── allocate.html
│   └── allocations.html
└── static/                 # Static files
    └── css/
        └── style.css
```

## Usage Guide

### 1. Add Faculties
- Navigate to **Faculties** page
- Add faculty manually or import from CSV
- Required fields: Faculty ID, Name, Gender, Designation

### 2. Add Classrooms
- Navigate to **Classrooms** page
- Add room number, capacity, and building information

### 3. Create Exam Sessions
- Navigate to **Exam Sessions** page
- Create sessions with:
  - Exam date
  - Shift number (1-4)
  - Exam type (Mid Sem / End Sem)
  - Classrooms with course and strength

### 4. Manage Leaves
- Navigate to **Leaves** page
- Add leave requests (full day or specific shift)
- System automatically reallocates affected duties

### 5. Generate Allocations
- Navigate to **Allocate** page
- Click "Generate Allocations"
- System applies all constraints automatically

### 6. View & Export
- View allocations on **View Allocations** page
- Export to PDF or Excel format

## Allocation Rules

### 1. Exam Type & Class Strength
- **Mid Semester:**
  - Class strength ≤ 20 → 1 faculty
  - Class strength > 20 → 2 faculties

- **End Semester:**
  - Class strength ≤ 80 → 2 faculties
  - Class strength > 80 → 3 faculties

### 2. Gender Priority
- Every class must have at least one female faculty
- If no female is available, constraint is relaxed

### 3. Designation Ratio
- Maintains ratio: **Professor : Associate Prof : Assistant Prof : Research Scholar = 1 : 2 : 2 : 2**

### 4. Leave Handling
- Supports full-day leave removal
- Supports shift-specific leave removal
- Automatic reallocation of affected duties

### 5. Randomization
- Random selection while respecting all constraints
- Load balancing across faculty members

## CSV Import Format

For faculty import, CSV should have these columns:
- `FacultyID`
- `Name`
- `Gender`
- `Department`
- `Designation`

## Export Formats

### PDF Export
- Professional formatted report
- Grouped by date and shift
- Includes all allocation details

### Excel Export
- Spreadsheet format
- Color-coded status
- Easy to filter and sort

## Scaling to Database

To scale this application with a database:

1. **Choose Database**: PostgreSQL, MySQL, or SQLite
2. **Use ORM**: SQLAlchemy or Flask-SQLAlchemy
3. **Migration Strategy**:
   - Replace `data_store` dictionary with database models
   - Convert routes to use database queries
   - Add database migrations (Flask-Migrate)

4. **Example Model Structure**:
```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Faculty(db.Model):
    faculty_id = db.Column(db.String(20), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    department = db.Column(db.String(100))
    designation = db.Column(db.String(50), nullable=False)

class ExamSession(db.Model):
    session_id = db.Column(db.String(50), primary_key=True)
    exam_date = db.Column(db.Date, nullable=False)
    shift_number = db.Column(db.Integer, nullable=False)
    exam_type = db.Column(db.String(20), nullable=False)
    # ... other fields
```

5. **Benefits of Database**:
   - Data persistence across restarts
   - Better performance for large datasets
   - Concurrent access support
   - Data integrity and relationships
   - Backup and recovery

## Production Deployment

1. **Change Secret Key**: Update `app.secret_key` in `app.py`
2. **Use Production Server**: Gunicorn or uWSGI
3. **Environment Variables**: Use `.env` file for configuration
4. **HTTPS**: Enable SSL/TLS certificates
5. **Error Logging**: Implement proper logging
6. **Database**: Migrate to database for production use

## Example Workflow

1. **Setup**:
   - Add 50+ faculty members
   - Add 20+ classrooms
   - Create exam sessions for all dates

2. **Leave Management**:
   - Add leave requests as they come in
   - System automatically reallocates

3. **Generation**:
   - Click "Generate Allocations"
   - Review results

4. **Export**:
   - Export to PDF for printing
   - Export to Excel for distribution

## Troubleshooting

### "Insufficient available faculty"
- Check leave requests
- Verify enough faculty in each designation category
- Add more faculty members

### "No allocations generated"
- Ensure exam sessions are created
- Verify classrooms are assigned to sessions
- Check faculty data is loaded

## License

This project is provided as-is for educational and institutional use.

## Support

For issues or questions, check the code comments and documentation in each file.

---

**Developed for efficient exam duty allocation with constraint compliance and fairness.**

