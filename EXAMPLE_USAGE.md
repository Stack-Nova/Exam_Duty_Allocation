# Example Usage - Exam Duty Allocation System

## Quick Start Example

### Step 1: Install and Run
```bash
pip install -r requirements.txt
python app.py
```

### Step 2: Add Sample Data

#### Add Faculties (via UI or CSV)
Sample CSV format:
```csv
FacultyID,Name,Gender,Department,Designation
FAC001,Dr. John Smith,Male,CS&E,Professor
FAC002,Dr. Jane Doe,Female,CS&E,Associate Professor
FAC003,Ms. Alice Johnson,Female,CS&E,Assistant Professor
FAC004,Mr. Bob Williams,Male,CS&E,Assistant Professor
FAC005,Ms. Carol Brown,Female,CS&E,Research Scholar
```

#### Add Classrooms
- Room: CS-101, Capacity: 50
- Room: CS-102, Capacity: 80
- Room: CS-201, Capacity: 30

#### Create Exam Session
- Date: 2025-12-15
- Shift: 1 (9:30 AM - 11:00 AM)
- Exam Type: End Sem
- Classrooms:
  - CS-101: Course "Data Structures", Strength: 45
  - CS-102: Course "Algorithms", Strength: 75
  - CS-201: Course "Database", Strength: 25

### Step 3: Generate Allocations
- Navigate to "Allocate" page
- Click "Generate Allocations"
- System will:
  - Calculate required faculty (2 for CS-101, 2 for CS-102, 2 for CS-201)
  - Apply gender constraint (at least one female per class)
  - Maintain designation ratio (1:2:2:2)
  - Randomly select while respecting constraints

### Step 4: View Results
- Navigate to "View Allocations"
- See all allocations grouped by date and shift
- Check status (success/failed)

### Step 5: Add Leave Request
- Navigate to "Leaves"
- Add leave for FAC001 from 2025-12-15 to 2025-12-15 (full day)
- System automatically reallocates affected duties

### Step 6: Export
- Click "Export PDF" for formatted report
- Click "Export Excel" for spreadsheet

## Expected Output Example

### Allocation Result:
```
Date: 2025-12-15
Shift 1:
  CS-101 - Data Structures (45 students)
    - Dr. Jane Doe (FAC002) - Associate Professor - Female
    - Ms. Alice Johnson (FAC003) - Assistant Professor - Female
  
  CS-102 - Algorithms (75 students)
    - Dr. John Smith (FAC001) - Professor - Male
    - Ms. Carol Brown (FAC005) - Research Scholar - Female
  
  CS-201 - Database (25 students)
    - Mr. Bob Williams (FAC004) - Assistant Professor - Male
    - Ms. Alice Johnson (FAC003) - Assistant Professor - Female
```

## Testing Different Scenarios

### Scenario 1: Mid Semester Exam
- Exam Type: Mid Sem
- Class Strength: 15 → Allocates 1 faculty
- Class Strength: 25 → Allocates 2 faculties

### Scenario 2: End Semester Exam
- Exam Type: End Sem
- Class Strength: 70 → Allocates 2 faculties
- Class Strength: 90 → Allocates 3 faculties

### Scenario 3: Leave Handling
- Add leave for faculty on specific date
- System finds affected allocations
- Reallocates to other available faculty
- Maintains all constraints

### Scenario 4: Gender Constraint
- If no female available → constraint relaxed
- If female available → at least one per class

### Scenario 5: Designation Ratio
- For 7 faculty needed:
  - 1 Professor
  - 2 Associate Professors
  - 2 Assistant Professors
  - 2 Research Scholars

## Tips

1. **Add all data first**: Faculties, classrooms, sessions
2. **Add leaves early**: Before generating allocations
3. **Review allocations**: Check for any issues
4. **Export regularly**: Keep backups of allocations
5. **Update leaves**: System reallocates automatically

## Common Issues & Solutions

### Issue: "Insufficient available faculty"
**Solution**: 
- Check leave requests
- Add more faculty members
- Verify designation distribution

### Issue: "No allocations generated"
**Solution**:
- Ensure exam sessions exist
- Verify classrooms are assigned
- Check faculty data is loaded

### Issue: "Designation ratio not maintained"
**Solution**:
- Ensure enough faculty in each category
- Check designation mapping in code
- Add more faculty if needed

