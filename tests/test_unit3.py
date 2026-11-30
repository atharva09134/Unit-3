"""Unit, module, file, exception and boundary tests for Unit 3.

Run from the unit3 folder:  python -m unittest discover -s tests -t . -v
"""
import json
import tempfile
import unittest
from pathlib import Path

from src import grading, reports, storage, student_manager as sm, validators
from src.exceptions import (DuplicateStudentError, InvalidInputError,
                            InvalidMarksError, StudentNotFoundError)


class TestGrading(unittest.TestCase):
    def test_average(self):
        self.assertEqual(grading.calculate_average([80, 90, 100]), 90.0)
        self.assertEqual(grading.calculate_average([]), 0.0)

    def test_grade_boundaries(self):
        cases = {90: "A+", 89.99: "A", 80: "A", 79.99: "B", 70: "B", 60: "C",
                 50: "D", 49.99: "F", 0: "F", 100: "A+"}
        for avg, expected in cases.items():
            self.assertEqual(grading.calculate_grade(avg), expected, f"average {avg}")

    def test_attendance(self):
        self.assertEqual(grading.calculate_attendance_percentage(75, 100), 75.0)
        self.assertEqual(grading.calculate_attendance_percentage(0, 0), 0.0)
        self.assertEqual(grading.attendance_status(74.9), "Shortage")
        self.assertEqual(grading.attendance_status(75), "Eligible")


class TestValidators(unittest.TestCase):
    def test_marks_boundaries(self):
        self.assertEqual(validators.validate_marks(0), 0)
        self.assertEqual(validators.validate_marks("100"), 100)
        self.assertEqual(validators.validate_marks("85.5"), 85.5)
        for bad in (-1, 101, "abc", "", None, "nan"):
            with self.assertRaises(InvalidMarksError, msg=f"value {bad!r}"):
                validators.validate_marks(bad)

    def test_roll_number(self):
        self.assertEqual(validators.validate_roll_number(" cs101 "), "CS101")
        for bad in ("", "101", "CS", "C S1", "CS-101"):
            with self.assertRaises(InvalidInputError):
                validators.validate_roll_number(bad)

    def test_name_semester_attendance(self):
        self.assertEqual(validators.validate_name("  asha   rao "), "Asha Rao")
        with self.assertRaises(InvalidInputError):
            validators.validate_name("R2D2")
        with self.assertRaises(InvalidInputError):
            validators.validate_semester(9)
        with self.assertRaises(InvalidInputError):
            validators.validate_semester("x")
        self.assertEqual(validators.validate_attendance("90", "100"), (90, 100))
        for attended, held in ((101, 100), (-1, 10), (5, 0), ("a", 5)):
            with self.assertRaises(InvalidInputError):
                validators.validate_attendance(attended, held)


class TestStudentManager(unittest.TestCase):
    def setUp(self):
        self.db = {}
        sm.add_student(self.db, "cs101", "asha rao", "cse", 3)

    def test_add_and_duplicate(self):
        self.assertIn("CS101", self.db)
        with self.assertRaises(DuplicateStudentError):
            sm.add_student(self.db, "CS101", "Someone Else", "ECE", 2)

    def test_search(self):
        self.assertEqual(sm.search_student(self.db, "CS101")["name"], "Asha Rao")
        with self.assertRaises(StudentNotFoundError):
            sm.search_student(self.db, "CS999")
        self.assertEqual(len(sm.search_by_name(self.db, "asha")), 1)
        self.assertEqual(sm.search_by_name(self.db, ""), [])

    def test_update_delete(self):
        sm.update_student(self.db, "CS101", name="asha k rao", semester="4")
        self.assertEqual(self.db["CS101"]["name"], "Asha K Rao")
        self.assertEqual(self.db["CS101"]["semester"], 4)
        with self.assertRaises(KeyError):
            sm.update_student(self.db, "CS101", marks={})
        sm.delete_student(self.db, "CS101")
        self.assertEqual(self.db, {})
        with self.assertRaises(StudentNotFoundError):
            sm.delete_student(self.db, "CS101")

    def test_marks_and_attendance(self):
        sm.enter_marks(self.db, "CS101", "Mathematics", "95")
        self.assertEqual(self.db["CS101"]["marks"]["Mathematics"], 95)
        with self.assertRaises(InvalidMarksError):
            sm.enter_marks(self.db, "CS101", "Mathematics", 120)
        self.assertEqual(self.db["CS101"]["marks"]["Mathematics"], 95)   # unchanged
        sm.record_attendance(self.db, "CS101", 80, 100)
        self.assertEqual(self.db["CS101"]["attendance"], {"attended": 80, "held": 100})


class TestStorage(unittest.TestCase):
    def test_save_and_load_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested" / "students.json"
            db = {}
            sm.add_student(db, "CS101", "Asha Rao", "CSE", 3)
            sm.enter_marks(db, "CS101", "Physics", 88)
            storage.save_data(db, path)
            self.assertEqual(storage.load_data(path), db)

    def test_missing_file_creates_empty_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing.json"
            self.assertEqual(storage.load_data(path), {})
            self.assertTrue(path.exists())

    def test_corrupted_file_is_backed_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "students.json"
            path.write_text("{ not valid json", encoding="utf-8")
            self.assertEqual(storage.load_data(path), {})
            self.assertTrue(path.with_suffix(".corrupt").exists())

    def test_wrong_json_type_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "students.json"
            path.write_text(json.dumps([1, 2, 3]), encoding="utf-8")
            self.assertEqual(storage.load_data(path), {})

    def test_log_is_appended_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "log.txt"
            storage.append_log("ADD", "CS101", log)
            storage.append_log("DELETE", "CS101", log)
            lines = log.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertIn("ADD", lines[0])


class TestReports(unittest.TestCase):
    def setUp(self):
        self.db = {}
        for roll, name, marks in (("CS101", "Asha Rao", (90, 100)), ("CS102", "Ravi Kumar", (50, 60))):
            sm.add_student(self.db, roll, name, "CSE", 3)
            for subject, mark in zip(sm.SUBJECTS, marks):
                sm.enter_marks(self.db, roll, subject, mark)
        sm.record_attendance(self.db, "CS101", 90, 100)

    def test_report_card_contents(self):
        text = reports.generate_report(self.db["CS101"])
        for expected in ("Asha Rao", "Average     : 95.0", "Grade       : A+", "90.0%"):
            self.assertIn(expected, text)

    def test_report_without_marks(self):
        sm.add_student(self.db, "EC201", "New Student", "ECE", 1)
        text = reports.generate_report(self.db["EC201"])
        self.assertIn("No marks entered yet.", text)
        self.assertIn("not recorded", text)

    def test_class_summary(self):
        text = reports.generate_class_summary(self.db)
        self.assertIn("Total students : 2", text)
        self.assertIn("Class average  : 75.0", text)
        self.assertIn("Highest        : Asha Rao (95.0)", text)
        self.assertEqual(reports.generate_class_summary({}), "No students available.")

    def test_save_report_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = storage.save_text_report("x.txt", "hello", Path(tmp))
            self.assertEqual(path.read_text(encoding="utf-8"), "hello")


if __name__ == "__main__":
    unittest.main()
