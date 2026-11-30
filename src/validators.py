"""Input validation functions. Each returns the cleaned value or raises an error."""
import re

from .exceptions import InvalidInputError, InvalidMarksError

MIN_MARKS = 0
MAX_MARKS = 100
ROLL_PATTERN = re.compile(r"^[A-Z]{2,4}\d{2,4}$")   # e.g. CS101, ECE2001


def validate_roll_number(roll_number):
    """Return the roll number in upper case, e.g. ' cs101 ' -> 'CS101'."""
    roll = str(roll_number).strip().upper()
    if not ROLL_PATTERN.match(roll):
        raise InvalidInputError(
            f"Invalid roll number '{roll_number}'. Use letters followed by digits, e.g. CS101."
        )
    return roll


def validate_name(name):
    """Return the name in Title Case (letters and spaces only)."""
    cleaned = " ".join(str(name).split())
    if cleaned == "" or not cleaned.replace(" ", "").isalpha():
        raise InvalidInputError("Name must contain only letters and spaces.")
    return cleaned.title()


def validate_department(department):
    cleaned = str(department).strip().upper()
    if cleaned == "":
        raise InvalidInputError("Department cannot be empty.")
    return cleaned


def validate_semester(semester):
    try:
        value = int(semester)
    except (TypeError, ValueError):
        raise InvalidInputError("Semester must be a whole number.") from None
    if not 1 <= value <= 8:
        raise InvalidInputError("Semester must be between 1 and 8.")
    return value


def validate_marks(marks):
    """Return marks as a number between 0 and 100 (int when whole, else float)."""
    try:
        value = float(marks)
    except (TypeError, ValueError):
        raise InvalidMarksError(f"Marks must be a number, got '{marks}'.") from None
    if value != value:   # NaN check
        raise InvalidMarksError("Marks cannot be NaN.")
    if not MIN_MARKS <= value <= MAX_MARKS:
        raise InvalidMarksError(f"Marks must be between {MIN_MARKS} and {MAX_MARKS}, got {value:g}.")
    return int(value) if value.is_integer() else round(value, 2)


def validate_attendance(attended, held):
    """Validate classes attended vs. classes held and return them as integers."""
    try:
        attended, held = int(attended), int(held)
    except (TypeError, ValueError):
        raise InvalidInputError("Attendance values must be whole numbers.") from None
    if held <= 0:
        raise InvalidInputError("Classes held must be greater than zero.")
    if attended < 0 or attended > held:
        raise InvalidInputError("Classes attended must be between 0 and classes held.")
    return attended, held
