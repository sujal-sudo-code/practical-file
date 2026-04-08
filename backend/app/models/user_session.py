"""Data models for user sessions and student information."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class FormStep(Enum):
    """Enumeration for form steps in the conversation."""
    STARTED = "started"
    EXPERIMENT_NO = "experiment_no"
    STUDENT_NAME = "student_name"
    UID = "uid"
    BRANCH = "branch"
    SECTION = "section"
    SEMESTER = "semester"
    DATE_OF_PERFORMANCE = "date_of_performance"
    SUBJECT_NAME = "subject_name"
    SUBJECT_CODE = "subject_code"
    AIM = "aim"
    OBJECTIVE = "objective"
    MORE_OBJECTIVES = "more_objectives"
    CODE = "code"
    MORE_CODES = "more_codes"
    SCREENSHOTS = "screenshots"
    READY_TO_GENERATE = "ready_to_generate"
    COMPLETED = "completed"


@dataclass
class StudentData:
    """Data class for student information."""
    experiment_no: Optional[str] = None
    student_name: Optional[str] = None
    uid: Optional[str] = None
    branch: Optional[str] = None
    section: Optional[str] = None
    semester: Optional[str] = None
    date_of_performance: Optional[str] = None
    subject_name: Optional[str] = None
    subject_code: Optional[str] = None
    aim: Optional[str] = None
    objective: Optional[str] = None
    extra_objectives: List[str] = field(default_factory=list)
    code: Optional[str] = None
    extra_codes: List[str] = field(default_factory=list)
    
    def is_complete(self) -> bool:
        """Check if all required fields are filled."""
        return all([
            self.experiment_no,
            self.student_name,
            self.uid,
            self.branch,
            self.section,
            self.semester,
            self.date_of_performance,
            self.subject_name,
            self.subject_code,
            self.aim,
            self.objective,
            self.code,
        ])
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'experiment_no': self.experiment_no,
            'student_name': self.student_name,
            'uid': self.uid,
            'branch': self.branch,
            'section': self.section,
            'semester': self.semester,
            'date_of_performance': self.date_of_performance,
            'subject_name': self.subject_name,
            'subject_code': self.subject_code,
            'aim': self.aim,
            'objective': self.objective,
            'extra_objectives': self.extra_objectives,
            'code': self.code,
            'extra_codes': self.extra_codes,
        }

    def all_objectives(self) -> List[str]:
        """Return all objectives, preserving order."""
        objectives = []

        if self.objective:
            objectives.append(self.objective)

        objectives.extend(item for item in self.extra_objectives if item)
        return objectives

    def all_codes(self) -> List[str]:
        """Return all code blocks, preserving order."""
        codes = []

        if self.code:
            codes.append(self.code)

        codes.extend(item for item in self.extra_codes if item)
        return codes


@dataclass
class UserSession:
    """Data class for managing user session state."""
    user_id: int
    current_step: FormStep = FormStep.STARTED
    student_data: StudentData = field(default_factory=StudentData)
    screenshots: List[str] = field(default_factory=list)
    
    def get_progress(self) -> tuple:
        """Get current progress in form completion (completed, total)."""
        progress_by_step = {
            FormStep.STARTED: 0,
            FormStep.EXPERIMENT_NO: 0,
            FormStep.STUDENT_NAME: 1,
            FormStep.UID: 2,
            FormStep.BRANCH: 3,
            FormStep.SECTION: 4,
            FormStep.SEMESTER: 5,
            FormStep.DATE_OF_PERFORMANCE: 6,
            FormStep.SUBJECT_NAME: 7,
            FormStep.SUBJECT_CODE: 8,
            FormStep.AIM: 9,
            FormStep.OBJECTIVE: 10,
            FormStep.MORE_OBJECTIVES: 11,
            FormStep.CODE: 11,
            FormStep.MORE_CODES: 12,
            FormStep.SCREENSHOTS: 12,
            FormStep.READY_TO_GENERATE: 12,
            FormStep.COMPLETED: 12,
        }

        total_steps = 12
        return progress_by_step.get(self.current_step, 0), total_steps
    
    def next_step(self) -> FormStep:
        """Get the next step in the conversation."""
        step_order = [
            FormStep.STARTED,
            FormStep.EXPERIMENT_NO,
            FormStep.STUDENT_NAME,
            FormStep.UID,
            FormStep.BRANCH,
            FormStep.SECTION,
            FormStep.SEMESTER,
            FormStep.DATE_OF_PERFORMANCE,
            FormStep.SUBJECT_NAME,
            FormStep.SUBJECT_CODE,
            FormStep.AIM,
            FormStep.OBJECTIVE,
            FormStep.MORE_OBJECTIVES,
            FormStep.CODE,
            FormStep.MORE_CODES,
            FormStep.SCREENSHOTS,
            FormStep.READY_TO_GENERATE,
        ]
        
        try:
            current_index = step_order.index(self.current_step)
            return step_order[current_index + 1]
        except (ValueError, IndexError):
            return FormStep.COMPLETED
