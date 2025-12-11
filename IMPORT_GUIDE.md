# Import Guide - Classrooms and Exam Sessions

## Overview

You can import classrooms and exam sessions from CSV or JSON files to quickly populate your system.

## Classrooms Import

### CSV Format

Create a CSV file with the following columns:
- `Room Number` (required)
- `Capacity` (optional, defaults to 0)
- `Building` (optional)

**Example CSV:**
```csv
Room Number,Capacity,Building
CS-101,50,Computer Science
CS-102,80,Computer Science
CS-201,30,Computer Science
AGRI-CR-101,24,Agriculture
```

**Alternative column names accepted:**
- `room_number` instead of `Room Number`
- `capacity` instead of `Capacity`
- `building` instead of `Building`

### JSON Format

Create a JSON file with an array of classroom objects:

```json
[
  {
    "room_number": "CS-101",
    "capacity": 50,
    "building": "Computer Science"
  },
  {
    "room_number": "CS-102",
    "capacity": 80,
    "building": "Computer Science"
  }
]
```

### How to Import

1. Navigate to **Classrooms** page
2. Click on **Import Classrooms** card
3. Select your CSV or JSON file
4. Click **Import File**
5. System will add all new classrooms (duplicates are skipped)

## Exam Sessions Import

### CSV Format

Create a CSV file with the following columns:
- `Exam Date` (required, format: YYYY-MM-DD)
- `Shift Number` (required, 1-4)
- `Shift Time` (optional, e.g., "9:30 AM - 11:00 AM")
- `Exam Type` (required, "Mid Sem" or "End Sem")
- `Classrooms` (required, format: `room1:course1:strength1|room2:course2:strength2`)

**Example CSV:**
```csv
Exam Date,Shift Number,Shift Time,Exam Type,Classrooms
2025-12-15,1,9:30 AM - 11:00 AM,End Sem,CS-101:Data Structures:45|CS-102:Algorithms:75
2025-12-15,2,11:30 AM - 1:00 PM,End Sem,CS-201:Database Systems:28|CS-202:Operating Systems:55
```

**Classrooms Format:**
- Separate multiple classrooms with `|` (pipe)
- Each classroom: `room_number:course_name:strength`
- Example: `CS-101:Data Structures:45|CS-102:Algorithms:75`

**Alternative column names accepted:**
- `exam_date` instead of `Exam Date`
- `shift_number` instead of `Shift Number`
- `shift_time` instead of `Shift Time`
- `exam_type` instead of `Exam Type`
- `classrooms` instead of `Classrooms`

### JSON Format

Create a JSON file with an array of session objects:

```json
[
  {
    "exam_date": "2025-12-15",
    "shift_number": 1,
    "shift_time": "9:30 AM - 11:00 AM",
    "exam_type": "End Sem",
    "classrooms": [
      {
        "room_number": "CS-101",
        "course": "Data Structures",
        "strength": 45
      },
      {
        "room_number": "CS-102",
        "course": "Algorithms",
        "strength": 75
      }
    ]
  }
]
```

### How to Import

1. Navigate to **Exam Sessions** page
2. Click on **Import Exam Sessions** card
3. Select your CSV or JSON file
4. Click **Import File**
5. System will create all sessions

## Sample Template Files

Two template files are provided:

1. **`sample_classrooms_template.csv`** - Example CSV for classrooms
2. **`sample_exam_sessions_template.csv`** - Example CSV for exam sessions

You can:
- Download these files
- Modify them with your data
- Import them back into the system

## Tips

### For Classrooms:
- Room numbers must be unique
- Duplicate room numbers will be skipped
- Capacity can be 0 if unknown
- Building name is optional

### For Exam Sessions:
- Dates must be in YYYY-MM-DD format
- Shift numbers must be 1, 2, 3, or 4
- Exam type must be "Mid Sem" or "End Sem"
- Classrooms must exist in the system (add them first)
- Course names can be any text
- Strength should be a number

### Best Practices:
1. **Import classrooms first** before importing exam sessions
2. **Verify room numbers** match between files
3. **Check dates** are in the correct format
4. **Test with small files** before importing large datasets
5. **Keep backups** of your import files

## Troubleshooting

### "Import error: ..."
- Check file format matches the examples
- Verify column names are correct
- Ensure dates are in YYYY-MM-DD format
- Check for special characters in data

### "No data imported"
- Verify file is CSV or JSON format
- Check file encoding (should be UTF-8)
- Ensure required columns/fields are present
- Verify data is not empty

### "Duplicate room number"
- System skips duplicates automatically
- Check if room already exists in system
- This is normal behavior - not an error

### "Invalid date format"
- Use YYYY-MM-DD format (e.g., 2025-12-15)
- Don't use slashes or other separators
- Ensure year is 4 digits

## Example Workflow

1. **Prepare Data:**
   - Create CSV files with your data
   - Or use the template files provided

2. **Import Classrooms:**
   - Go to Classrooms page
   - Import your classrooms CSV/JSON
   - Verify all rooms are added

3. **Import Exam Sessions:**
   - Go to Exam Sessions page
   - Import your sessions CSV/JSON
   - Verify all sessions are created

4. **Verify:**
   - Check classrooms list
   - Check exam sessions list
   - Review dates and assignments

5. **Generate Allocations:**
   - Add faculties (if not done)
   - Generate allocations
   - Export results

---

**Note**: The system uses in-memory storage. Data will be lost when the server restarts unless you export it or use the sample data loader.

