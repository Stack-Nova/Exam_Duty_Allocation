"""
Allocation Engine - Core algorithm for exam duty allocation
Implements all constraints: exam type, class strength, gender, designation ratio, randomization
"""

import random
from datetime import date, datetime
from typing import List, Dict, Set, Optional
from collections import defaultdict


class AllocationEngine:
    """Core allocation engine with all business rules"""
    
    # Designation ratio: Professor : Associate Prof : Assistant Prof : Research Scholar = 1 : 2 : 2 : 2
    DESIGNATION_RATIO = {
        'Professor': 1,
        'Associate Professor': 2,
        'Assistant Professor': 2,
        'Research Scholar': 2
    }
    
    # Designation category mapping
    DESIGNATION_CATEGORIES = {
        'Professor': 'Professor',
        'Associate Professor': 'Associate Professor',
        'Assoicate Professor': 'Associate Professor',  # Handle typo
        'Assistant Professor': 'Assistant Professor',
        'Assistant professor': 'Assistant Professor',
        'Assistant Professor(Ad Hoc)': 'Assistant Professor',
        'Lecturer': 'Assistant Professor',
        'Senior Lecturer': 'Assistant Professor',
        'Research Scholar': 'Research Scholar'
    }
    
    def __init__(self):
        """Initialize allocation engine"""
        self.faculty_duty_count = defaultdict(int)
    
    def calculate_required_faculty_count(self, exam_type: str, class_strength: int) -> int:
        """
        Calculate required number of faculty based on exam type and class strength
        
        Rules:
        - Mid Sem: ≤20 → 1 faculty, >20 → 2 faculties
        - End Sem: ≤80 → 2 faculties, >80 → 3 faculties
        """
        if exam_type == 'Mid Sem':
            return 1 if class_strength <= 20 else 2
        elif exam_type == 'End Sem':
            return 2 if class_strength <= 80 else 3
        else:
            # Default to End Sem
            return 2 if class_strength <= 80 else 3
    
    def is_faculty_available(self, faculty_id: str, exam_date: date, 
                            shift_number: int, leave_requests: List[Dict]) -> bool:
        """Check if faculty is available for a specific date and shift"""
        for leave in leave_requests:
            if leave['faculty_id'] != faculty_id:
                continue
            
            start_date = datetime.fromisoformat(leave['start_date']).date()
            end_date = datetime.fromisoformat(leave['end_date']).date()
            
            if not (start_date <= exam_date <= end_date):
                continue
            
            # Check if full day leave or specific shift
            if leave['is_full_day']:
                return False
            
            if leave.get('shift_number') == shift_number:
                return False
        
        return True
    
    def get_available_faculties(self, exam_date: date, shift_number: int,
                                faculties: List[Dict], leave_requests: List[Dict],
                                exclude_ids: Set[str] = None,
                                already_allocated: Set[str] = None,
                                consecutive_shifts: Set[str] = None) -> List[Dict]:
        """Get list of available faculties for a date and shift"""
        exclude = exclude_ids or set()
        allocated = already_allocated or set()
        consecutive = consecutive_shifts or set()
        available = []
        
        for faculty in faculties:
            faculty_id = faculty['faculty_id']
            
            # Skip if excluded, already allocated, or has consecutive shift
            if faculty_id in exclude or faculty_id in allocated or faculty_id in consecutive:
                continue
            
            if self.is_faculty_available(faculty_id, exam_date, 
                                       shift_number, leave_requests):
                available.append(faculty)
        
        return available
    
    def get_designation_distribution(self, total_faculty: int) -> Dict[str, int]:
        """Calculate designation distribution based on ratio 1:2:2:2"""
        total_ratio = sum(self.DESIGNATION_RATIO.values())  # 7
        
        distribution = {}
        allocated = 0
        
        # Calculate base counts
        for designation, ratio in self.DESIGNATION_RATIO.items():
            count = max(1, int((total_faculty * ratio) / total_ratio))
            distribution[designation] = count
            allocated += count
        
        # Adjust if short
        if allocated < total_faculty:
            remaining = total_faculty - allocated
            categories = list(self.DESIGNATION_RATIO.keys())
            for i in range(remaining):
                cat = categories[i % len(categories)]
                distribution[cat] = distribution.get(cat, 0) + 1
        
        return distribution
    
    def select_faculties_with_constraints(self,
                                        available_faculties: List[Dict],
                                        required_count: int,
                                        designation_distribution: Dict[str, int],
                                        must_have_female: bool = True) -> List[Dict]:
        """Select faculties respecting designation ratio and gender constraints"""
        selected = []
        used_faculty_ids = set()
        
        # Group available by designation and gender
        available_by_designation = defaultdict(list)
        available_by_gender = defaultdict(list)
        
        for faculty in available_faculties:
            designation = faculty['designation']
            category = self.DESIGNATION_CATEGORIES.get(designation, 'Assistant Professor')
            available_by_designation[category].append(faculty)
            available_by_gender[faculty['gender']].append(faculty)
        
        # Step 1: Ensure at least one female (if required and available)
        if must_have_female and len(available_by_gender.get('Female', [])) > 0:
            female_candidates = [f for f in available_by_gender['Female'] 
                               if f['faculty_id'] not in used_faculty_ids]
            if female_candidates:
                # Try to select female with appropriate designation
                selected_female = None
                for category, count in designation_distribution.items():
                    if count > 0:
                        category_females = [f for f in female_candidates 
                                          if self.DESIGNATION_CATEGORIES.get(
                                              f['designation'], 'Assistant Professor') == category]
                        if category_females:
                            selected_female = random.choice(category_females)
                            break
                
                if not selected_female:
                    selected_female = random.choice(female_candidates)
                
                selected.append(selected_female)
                used_faculty_ids.add(selected_female['faculty_id'])
                
                # Update designation distribution
                category = self.DESIGNATION_CATEGORIES.get(
                    selected_female['designation'], 'Assistant Professor')
                if category in designation_distribution:
                    designation_distribution[category] = max(0, designation_distribution[category] - 1)
        
        # Step 2: Fill remaining slots respecting designation distribution
        remaining_count = required_count - len(selected)
        
        # Create candidates pool by designation
        candidates_by_designation = {}
        for category in designation_distribution.keys():
            candidates = [f for f in available_faculties 
                         if f['faculty_id'] not in used_faculty_ids and
                         self.DESIGNATION_CATEGORIES.get(
                             f['designation'], 'Assistant Professor') == category]
            candidates_by_designation[category] = candidates
        
        # Allocate based on designation distribution
        for category, needed_count in designation_distribution.items():
            if needed_count <= 0 or remaining_count <= 0:
                continue
            
            candidates = candidates_by_designation.get(category, [])
            if not candidates:
                continue
            
            # Randomly select from candidates
            count_to_select = min(needed_count, len(candidates), remaining_count)
            selected_from_category = random.sample(candidates, count_to_select)
            
            selected.extend(selected_from_category)
            for f in selected_from_category:
                used_faculty_ids.add(f['faculty_id'])
            
            remaining_count -= count_to_select
        
        # Step 3: Fill remaining from any available (relax designation)
        if remaining_count > 0:
            remaining_candidates = [f for f in available_faculties 
                                 if f['faculty_id'] not in used_faculty_ids]
            if remaining_candidates:
                count_to_select = min(remaining_count, len(remaining_candidates))
                additional = random.sample(remaining_candidates, count_to_select)
                selected.extend(additional)
        
        return selected[:required_count]
    
    def allocate_single_duty(self,
                            exam_type: str,
                            class_strength: int,
                            exam_date: date,
                            shift_number: int,
                            room_number: str,
                            course: str,
                            faculties: List[Dict],
                            leave_requests: List[Dict],
                            already_allocated: Set[str] = None,
                            consecutive_shifts: Set[str] = None) -> Dict:
        """Allocate faculty for a single exam duty"""
        # Calculate required faculty count
        required_count = self.calculate_required_faculty_count(exam_type, class_strength)
        
        # Get designation distribution
        designation_distribution = self.get_designation_distribution(required_count)
        
        # Get available faculties (excluding those already allocated at same time or consecutive shifts)
        available_faculties = self.get_available_faculties(
            exam_date, shift_number, faculties, leave_requests,
            already_allocated=already_allocated,
            consecutive_shifts=consecutive_shifts
        )
        
        if len(available_faculties) < required_count:
            raise ValueError(
                f"Insufficient available faculty. Required: {required_count}, "
                f"Available: {len(available_faculties)}"
            )
        
        # Check if female faculty available
        female_available = any(f['gender'] == 'Female' for f in available_faculties)
        
        # Select faculties with constraints
        selected = self.select_faculties_with_constraints(
            available_faculties,
            required_count,
            designation_distribution.copy(),
            must_have_female=female_available
        )
        
        # Update duty counts
        for faculty in selected:
            self.faculty_duty_count[faculty['faculty_id']] += 1
        
        return {
            'exam_date': exam_date.isoformat(),
            'shift_number': shift_number,
            'room_number': room_number,
            'course': course,
            'class_strength': class_strength,
            'exam_type': exam_type,
            'allocated_faculties': selected,
            'required_count': required_count,
            'actual_count': len(selected),
            'status': 'success'
        }
    
    def generate_allocations(self,
                           faculties: List[Dict],
                           exam_sessions: List[Dict],
                           classrooms: List[Dict],
                           leave_requests: List[Dict]) -> List[Dict]:
        """Generate allocations for all exam sessions"""
        allocations = []
        
        # Reset duty counts
        self.faculty_duty_count = defaultdict(int)
        
        # Track allocated faculty by date/shift to prevent double-booking
        # Key: (exam_date, shift_number), Value: set of faculty_ids
        allocated_by_timeslot = defaultdict(set)
        
        # Track faculty by date to check for consecutive shifts
        # Key: exam_date, Value: dict of {shift_number: set of faculty_ids}
        faculty_by_date_shift = defaultdict(lambda: defaultdict(set))
        
        for session in exam_sessions:
            exam_date = datetime.fromisoformat(session['exam_date']).date()
            shift_number = session['shift_number']
            exam_type = session['exam_type']
            
            # Get the set of already-allocated faculty for this date/shift
            timeslot_key = (exam_date, shift_number)
            already_allocated = allocated_by_timeslot[timeslot_key]
            
            # Get faculty assigned to consecutive shifts (previous and next shift on same date)
            consecutive_shifts = set()
            if shift_number > 1:
                # Check previous shift
                prev_shift = shift_number - 1
                consecutive_shifts.update(faculty_by_date_shift[exam_date][prev_shift])
            if shift_number < 4:
                # Check next shift
                next_shift = shift_number + 1
                consecutive_shifts.update(faculty_by_date_shift[exam_date][next_shift])
            
            # Get classrooms for this session
            session_classrooms = session.get('classrooms', [])
            
            for room_data in session_classrooms:
                room_number = room_data.get('room_number')
                course = room_data.get('course', '')
                class_strength = room_data.get('strength', 0)
                
                # Find classroom capacity if not provided
                if not class_strength:
                    classroom = next((c for c in classrooms 
                                   if c['room_number'] == room_number), None)
                    if classroom:
                        class_strength = classroom.get('capacity', 0)
                
                try:
                    allocation = self.allocate_single_duty(
                        exam_type=exam_type,
                        class_strength=class_strength,
                        exam_date=exam_date,
                        shift_number=shift_number,
                        room_number=room_number,
                        course=course,
                        faculties=faculties,
                        leave_requests=leave_requests,
                        already_allocated=already_allocated,
                        consecutive_shifts=consecutive_shifts
                    )
                    
                    # Update the allocated set for this timeslot
                    for faculty in allocation['allocated_faculties']:
                        faculty_id = faculty['faculty_id']
                        already_allocated.add(faculty_id)
                        faculty_by_date_shift[exam_date][shift_number].add(faculty_id)
                    
                    allocations.append(allocation)
                except Exception as e:
                    # Create failed allocation record
                    allocations.append({
                        'exam_date': exam_date.isoformat(),
                        'shift_number': shift_number,
                        'room_number': room_number,
                        'course': course,
                        'class_strength': class_strength,
                        'exam_type': exam_type,
                        'allocated_faculties': [],
                        'status': 'failed',
                        'error': str(e)
                    })
        
        return allocations
    
    def reallocate_duty(self,
                       allocation: Dict,
                       removed_faculty_id: str,
                       faculties: List[Dict],
                       leave_requests: List[Dict],
                       already_allocated: Set[str] = None,
                       consecutive_shifts: Set[str] = None) -> Dict:
        """Reallocate a duty when a faculty is removed"""
        current_faculties = allocation.get('allocated_faculties', [])
        
        # Remove the faculty on leave
        remaining_faculties = [
            f for f in current_faculties 
            if f['faculty_id'] != removed_faculty_id
        ]
        
        # Calculate how many more needed
        required_count = allocation.get('required_count', len(current_faculties))
        needed_count = required_count - len(remaining_faculties)
        
        if needed_count <= 0:
            # Already have enough
            allocation['allocated_faculties'] = remaining_faculties
            allocation['reallocated'] = True
            return allocation
        
        # Get exam details
        exam_date = datetime.fromisoformat(allocation['exam_date']).date()
        shift_number = allocation['shift_number']
        exam_type = allocation.get('exam_type', 'End Sem')
        class_strength = allocation.get('class_strength', 0)
        
        # Get available faculties (excluding already allocated)
        exclude_ids = {f['faculty_id'] for f in remaining_faculties}
        # Combine with already_allocated set (faculty allocated to other exams at same time)
        combined_excluded = exclude_ids.copy()
        if already_allocated:
            combined_excluded.update(already_allocated)
        
        # Also check for consecutive shifts
        consecutive = consecutive_shifts or set()
        
        available_faculties = self.get_available_faculties(
            exam_date, shift_number, faculties, leave_requests, 
            exclude_ids=exclude_ids,
            already_allocated=combined_excluded,
            consecutive_shifts=consecutive
        )
        
        if len(available_faculties) < needed_count:
            allocation['allocated_faculties'] = remaining_faculties
            allocation['status'] = 'partial'
            allocation['error'] = f'Insufficient faculty. Need {needed_count}, available {len(available_faculties)}'
            return allocation
        
        # Get designation distribution
        designation_distribution = self.get_designation_distribution(required_count)
        
        # Adjust based on remaining faculties
        for faculty in remaining_faculties:
            designation = faculty['designation']
            category = self.DESIGNATION_CATEGORIES.get(designation, 'Assistant Professor')
            if category in designation_distribution:
                designation_distribution[category] = max(0, designation_distribution[category] - 1)
        
        # Check gender constraint
        has_female = any(f['gender'] == 'Female' for f in remaining_faculties)
        female_available = any(f['gender'] == 'Female' for f in available_faculties)
        
        # Select additional faculties
        additional = self.select_faculties_with_constraints(
            available_faculties,
            needed_count,
            designation_distribution,
            must_have_female=(not has_female and female_available)
        )
        
        # Update allocation
        allocation['allocated_faculties'] = remaining_faculties + additional
        allocation['reallocated'] = True
        allocation['removed_faculty_id'] = removed_faculty_id
        
        return allocation

