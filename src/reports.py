"""Report generation: individual report cards and the class summary."""
from .grading import (attendance_status, calculate_attendance_percentage,
                      calculate_average, calculate_grade)
from .storage import save_text_report


def student_average(record):
    return calculate_average(list(record["marks"].values()))


def generate_report(record):
    """Return a formatted report card (string) for one student."""
    marks = record["marks"]
    average = student_average(record)
    att = record["attendance"]
    att_pct = calculate_attendance_percentage(att["attended"], att["held"])

    lines = [
        "=" * 48,
        "              STUDENT REPORT CARD",
        "=" * 48,
        f"Roll Number : {record['roll_number']}",
        f"Name        : {record['name']}",
        f"Department  : {record['department']}    Semester: {record['semester']}",
        "-" * 48,
        f"{'No.':<5}{'Subject':<20}{'Marks':>8}",
        "-" * 48,
    ]
    if marks:
        for number, (subject, mark) in enumerate(marks.items(), start=1):
            lines.append(f"{number:<5}{subject:<20}{mark:>8}")
        best = max(marks, key=marks.get)
        worst = min(marks, key=marks.get)
        lines += ["-" * 48,
                  f"Total       : {sum(marks.values())} / {len(marks) * 100}",
                  f"Average     : {average}",
                  f"Grade       : {calculate_grade(average)}",
                  f"Best subject: {best} ({marks[best]})   Weakest: {worst} ({marks[worst]})"]
    else:
        lines.append("No marks entered yet.")
    lines.append("-" * 48)
    if att["held"]:
        lines.append(f"Attendance  : {att['attended']}/{att['held']} = {att_pct}% "
                     f"({attendance_status(att_pct)})")
    else:
        lines.append("Attendance  : not recorded")
    lines.append("=" * 48)
    return "\n".join(lines)


def save_report_card(record):
    """Write the report card to reports/<ROLL>_report.txt and return the path."""
    return save_text_report(f"{record['roll_number']}_report.txt", generate_report(record) + "\n")


def generate_class_summary(students):
    """Return a text summary of the whole class (uses sum, max, min, len, sorted, zip)."""
    if len(students) == 0:
        return "No students available."
    ordered = sorted(students.values(), key=student_average, reverse=True)
    averages = [student_average(s) for s in ordered]
    names = [s["name"] for s in ordered]

    lines = ["CLASS SUMMARY", "=" * 48,
             f"Total students : {len(students)}",
             f"Class average  : {calculate_average(averages)}",
             f"Highest        : {names[0]} ({max(averages)})",
             f"Lowest         : {names[-1]} ({min(averages)})",
             "", "Rank list", "-" * 48]
    for rank, (name, avg, record) in enumerate(zip(names, averages, ordered), start=1):
        lines.append(f"{rank:>2}. {name:<20}{avg:>7}   {calculate_grade(avg):<3} {record['department']}")
    return "\n".join(lines)
