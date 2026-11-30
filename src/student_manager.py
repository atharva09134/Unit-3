"""CRUD operations on the in-memory student database.

The database is a dict keyed by roll number:
    {
      "CS101": {
          "roll_number": "CS101", "name": "Asha Rao", "department": "CSE", "semester": 3,
          "marks": {"Mathematics": 92, ...},
          "attendance": {"attended": 90, "held": 100}
      }
    }
"""
from .exceptions import DuplicateStudentError, StudentNotFoundError
from .validators import (validate_attendance, validate_department, validate_marks,
                         validate_name, validate_roll_number, validate_semester)

SUBJECTS = ["Mathematics", "Physics", "Programming", "English", "Data Structures"]


def add_student(students, roll_number, name, department, semester):
    """Register a new student with empty marks and attendance."""
    roll = validate_roll_number(roll_number)
    if roll in students:
        raise DuplicateStudentError(f"Roll number {roll} already exists.")
    record = {
        "roll_number": roll,
        "name": validate_name(name),
        "department": validate_department(department),
        "semester": validate_semester(semester),
        "marks": {},
        "attendance": {"attended": 0, "held": 0},
    }
    students[roll] = record
    return record


def search_student(students, roll_number):
    """Return the record for a roll number or raise StudentNotFoundError."""
    roll = validate_roll_number(roll_number)
    if roll not in students:
        raise StudentNotFoundError(f"No student found with roll number {roll}.")
    return students[roll]


def search_by_name(students, text):
    """Return all students whose name contains the text (case-insensitive)."""
    text = text.strip().lower()
    return [s for s in students.values() if text != "" and text in s["name"].lower()]


def update_student(students, roll_number, **changes):
    """Update name, department and/or semester of an existing student."""
    record = search_student(students, roll_number)
    validators = {"name": validate_name, "department": validate_department,
                  "semester": validate_semester}
    for field, value in changes.items():
        if field not in validators:
            raise KeyError(f"Field '{field}' cannot be updated.")
        record[field] = validators[field](value)
    return record


def delete_student(students, roll_number):
    """Remove a student and return the deleted record."""
    record = search_student(students, roll_number)
    return students.pop(record["roll_number"])


def enter_marks(students, roll_number, subject, marks):
    """Set (or overwrite) the marks of one subject."""
    record = search_student(students, roll_number)
    record["marks"][subject] = validate_marks(marks)
    return record


def record_attendance(students, roll_number, attended, held):
    """Set the attendance (classes attended out of classes held)."""
    record = search_student(students, roll_number)
    attended, held = validate_attendance(attended, held)
    record["attendance"] = {"attended": attended, "held": held}
    return record


def list_students(students):
    """Return all records sorted by roll number."""
    return [students[roll] for roll in sorted(students)]
