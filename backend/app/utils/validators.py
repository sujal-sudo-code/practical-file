"""Input validation module."""

from typing import Tuple


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class FieldValidator:
    """Validates user input for form fields."""
    
    MIN_LENGTH = 2
    MAX_LENGTH = 500
    
    @staticmethod
    def validate_experiment_no(value: str) -> Tuple[bool, str]:
        """Validate experiment number."""
        value = value.strip()
        
        if not value:
            return False, "Experiment number cannot be empty."
        
        if len(value) > 50:
            return False, "Experiment number is too long (max 50 characters)."
        
        return True, value
    
    @staticmethod
    def validate_student_name(value: str) -> Tuple[bool, str]:
        """Validate student name."""
        value = value.strip()
        
        if not value:
            return False, "Name cannot be empty."
        
        if len(value) < FieldValidator.MIN_LENGTH:
            return False, f"Name too short (minimum {FieldValidator.MIN_LENGTH} characters)."
        
        if len(value) > 100:
            return False, "Name too long (maximum 100 characters)."
        
        # Check if name contains mostly letters
        letters = sum(1 for c in value if c.isalpha() or c.isspace())
        if letters < len(value) * 0.7:
            return False, "Name should contain mostly letters."
        
        return True, value
    
    @staticmethod
    def validate_uid(value: str) -> Tuple[bool, str]:
        """Validate UID."""
        value = value.strip().upper()
        
        if not value:
            return False, "UID cannot be empty."
        
        if len(value) > 50:
            return False, "UID is too long."
        
        return True, value
    
    @staticmethod
    def validate_branch(value: str) -> Tuple[bool, str]:
        """Validate branch."""
        value = value.strip()
        
        if not value:
            return False, "Branch cannot be empty."
        
        if len(value) < 2 or len(value) > 100:
            return False, "Branch should be between 2 and 100 characters."
        
        return True, value
    
    @staticmethod
    def validate_section(value: str) -> Tuple[bool, str]:
        """Validate section."""
        value = value.strip().upper()
        
        if not value:
            return False, "Section/Group cannot be empty."
        
        if len(value) > 20:
            return False, "Section/Group name is too long."
        
        return True, value
    
    @staticmethod
    def validate_semester(value: str) -> Tuple[bool, str]:
        """Validate semester."""
        value = value.strip()
        
        if not value:
            return False, "Semester cannot be empty."
        
        try:
            sem_num = int(value)
            if 1 <= sem_num <= 8:
                return True, value
            else:
                return False, "Semester should be between 1 and 8."
        except ValueError:
            return False, "Semester should be a valid number (1-8)."
    
    @staticmethod
    def validate_date(value: str) -> Tuple[bool, str]:
        """Validate date of performance."""
        value = value.strip()
        
        if not value:
            return False, "Date cannot be empty."
        
        # Accept common date formats
        if len(value) < 6 or len(value) > 20:
            return False, "Date format doesn't look right. Try DD/MM/YYYY or DD-MM-YYYY."
        
        return True, value
    
    @staticmethod
    def validate_subject_name(value: str) -> Tuple[bool, str]:
        """Validate subject name."""
        value = value.strip()
        
        if not value:
            return False, "Subject name cannot be empty."
        
        if len(value) < 3 or len(value) > 100:
            return False, "Subject name should be between 3 and 100 characters."
        
        return True, value
    
    @staticmethod
    def validate_subject_code(value: str) -> Tuple[bool, str]:
        """Validate subject code."""
        value = value.strip().upper()
        
        if not value:
            return False, "Subject code cannot be empty."
        
        if len(value) > 20:
            return False, "Subject code is too long."
        
        return True, value
    
    @staticmethod
    def validate_aim(value: str) -> Tuple[bool, str]:
        """Validate aim."""
        value = value.strip()
        
        if not value:
            return False, "Aim cannot be empty."
        
        if len(value) < 10:
            return False, "Aim should be at least 10 characters long."
        
        if len(value) > FieldValidator.MAX_LENGTH:
            return False, f"Aim is too long (maximum {FieldValidator.MAX_LENGTH} characters)."
        
        return True, value
    
    @staticmethod
    def validate_objective(value: str) -> Tuple[bool, str]:
        """Validate objective."""
        value = value.strip()
        
        if not value:
            return False, "Objective cannot be empty."
        
        if len(value) < 10:
            return False, "Objective should be at least 10 characters long."
        
        if len(value) > FieldValidator.MAX_LENGTH:
            return False, f"Objective is too long (maximum {FieldValidator.MAX_LENGTH} characters)."
        
        return True, value
    
    @staticmethod
    def validate_code(value: str) -> Tuple[bool, str]:
        """Validate code."""
        value = value.strip()
        
        if not value:
            return False, "Code cannot be empty."
        
        if len(value) < 10:
            return False, "Code should be at least 10 characters long."
        
        if len(value) > 5000:
            return False, "Code is too long (maximum 5000 characters)."
        
        return True, value
    
    @classmethod
    def validate_field(cls, field_name: str, value: str) -> Tuple[bool, str]:
        """Validate a field by name."""
        validators = {
            "experiment_no": cls.validate_experiment_no,
            "student_name": cls.validate_student_name,
            "uid": cls.validate_uid,
            "branch": cls.validate_branch,
            "section": cls.validate_section,
            "semester": cls.validate_semester,
            "date_of_performance": cls.validate_date,
            "subject_name": cls.validate_subject_name,
            "subject_code": cls.validate_subject_code,
            "aim": cls.validate_aim,
            "objective": cls.validate_objective,
            "code": cls.validate_code,
        }
        
        if field_name not in validators:
            return False, f"Unknown field: {field_name}"
        
        return validators[field_name](value)
