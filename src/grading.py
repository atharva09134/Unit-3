"""Calculation functions: average, grade and attendance percentage."""


def calculate_average(marks):
    """Return the average of a list of marks, rounded to 2 decimals (0 if empty)."""
    if len(marks) == 0:
        return 0.0
    return round(sum(marks) / len(marks), 2)


def calculate_grade(average):
    """Convert an average mark into a letter grade."""
    if average >= 90:
        return "A+"
    if average >= 80:
        return "A"
    if average >= 70:
        return "B"
    if average >= 60:
        return "C"
    if average >= 50:
        return "D"
    return "F"


def calculate_attendance_percentage(attended, held):
    """Attendance percentage rounded to 1 decimal (0 if no classes were held)."""
    if held == 0:
        return 0.0
    return round(attended / held * 100, 1)


def attendance_status(percentage, required=75):
    return "Eligible" if percentage >= required else "Shortage"
