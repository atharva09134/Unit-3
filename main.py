"""
Student Record and Academic Management System - Version 3
Unit 3: Modular Programming and Persistent Data Management

Run:  python main.py
Data is stored in data/students.json and report cards in reports/.
"""
from src.exceptions import AcademicError
from src.reports import generate_class_summary, generate_report, save_report_card
from src.storage import append_log, load_data, save_data
from src.student_manager import (SUBJECTS, add_student, delete_student, enter_marks,
                                 list_students, record_attendance, search_by_name,
                                 search_student, update_student)
from src.reports import student_average
from src.grading import calculate_grade

MENU = """
============ MAIN MENU ============
 1. Add student
 2. Search student
 3. Update student
 4. Delete student
 5. Enter / update marks
 6. Record attendance
 7. Display all students
 8. Generate report card
 9. Class summary report
 0. Save and exit
"""


def ask(prompt):
    return input(prompt).strip()


def choose_subject():
    """Let the user pick a subject by number; raises ValueError on bad input."""
    for number, subject in enumerate(SUBJECTS, start=1):
        print(f"  {number}. {subject}")
    index = int(ask("Subject number: "))
    if not 1 <= index <= len(SUBJECTS):
        raise ValueError("Subject number out of range.")
    return SUBJECTS[index - 1]


def show_students(students):
    if not students:
        print("No records available.")
        return
    print(f"{'Roll':<9}{'Name':<20}{'Dept':<7}{'Sem':<5}{'Avg':<8}{'Grade':<6}{'Att%'}")
    print("-" * 62)
    for record in list_students(students):
        avg = student_average(record)
        att = record["attendance"]
        att_pct = round(att["attended"] / att["held"] * 100, 1) if att["held"] else "-"
        print(f"{record['roll_number']:<9}{record['name']:<20}{record['department']:<7}"
              f"{record['semester']:<5}{avg:<8}{calculate_grade(avg):<6}{att_pct}")


def handle_choice(choice, students):
    """Run one menu action. Any AcademicError/ValueError is handled by the caller."""
    if choice == "1":
        record = add_student(students, ask("Roll number: "), ask("Name: "),
                             ask("Department: "), ask("Semester (1-8): "))
        append_log("ADD_STUDENT", record["roll_number"])
        print(f"Student {record['name']} added.")
    elif choice == "2":
        query = ask("Enter roll number or part of a name: ")
        try:
            record = search_student(students, query)
            matches = [record]
        except AcademicError:
            matches = search_by_name(students, query)
        if not matches:
            print("No matching student found.")
        for record in matches:
            print(generate_report(record))
    elif choice == "3":
        roll = ask("Roll number to update: ")
        search_student(students, roll)          # raises if missing
        changes = {}
        for field, label in (("name", "New name"), ("department", "New department"),
                             ("semester", "New semester")):
            value = ask(f"{label} (Enter to keep current): ")
            if value:
                changes[field] = value
        update_student(students, roll, **changes)
        append_log("UPDATE_STUDENT", roll.upper())
        print("Record updated.")
    elif choice == "4":
        roll = ask("Roll number to delete: ")
        record = search_student(students, roll)
        if ask(f"Delete {record['name']}? (yes/no): ").lower() == "yes":
            delete_student(students, roll)
            append_log("DELETE_STUDENT", record["roll_number"])
            print("Record deleted.")
        else:
            print("Deletion cancelled.")
    elif choice == "5":
        roll = ask("Roll number: ")
        search_student(students, roll)
        subject = choose_subject()
        enter_marks(students, roll, subject, ask(f"Marks in {subject} (0-100): "))
        append_log("ENTER_MARKS", f"{roll.upper()} {subject}")
        print("Marks saved.")
    elif choice == "6":
        roll = ask("Roll number: ")
        search_student(students, roll)
        record_attendance(students, roll, ask("Classes attended: "), ask("Classes held: "))
        append_log("ATTENDANCE", roll.upper())
        print("Attendance saved.")
    elif choice == "7":
        show_students(students)
    elif choice == "8":
        record = search_student(students, ask("Roll number: "))
        print(generate_report(record))
        path = save_report_card(record)
        append_log("REPORT_CARD", record["roll_number"])
        print(f"Report card saved to {path}")
    elif choice == "9":
        print(generate_class_summary(students))
    else:
        print("Invalid choice. Please enter a number from the menu.")


def main():
    students = load_data()
    print("=" * 56)
    print("  STUDENT RECORD & ACADEMIC MANAGEMENT SYSTEM  (v3.0)")
    print(f"  {len(students)} record(s) loaded from file")
    print("=" * 56)

    while True:
        print(MENU)
        try:
            choice = ask("Enter choice: ")
            if choice == "0":
                break
            handle_choice(choice, students)
            if choice in {"1", "3", "4", "5", "6"}:
                save_data(students)                      # persist every change
        except AcademicError as error:                   # our own validation errors
            print(f"[error] {error}")
        except ValueError as error:                      # e.g. non-numeric subject number
            print(f"[error] Invalid input: {error}")
        except OSError as error:                         # file problems
            print(f"[file error] {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed. Saving and exiting.")
            break

    save_data(students)
    print("Data saved. Goodbye!")


if __name__ == "__main__":
    main()
