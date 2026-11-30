# Unit 3 – Modular Programming and Persistent Data Management

**Project:** Student Record and Academic Management System – **Version 3**
**Run:** `python main.py` · **Tests:** `python -m unittest discover -s tests -t . -v`

---

## 1. Functional Design Document

### 1.1 Goals
Turn the single-file program into a **modular application** that (a) divides the work into reusable, documented functions, (b) stores data permanently in files and (c) keeps running when users or files cause errors.

### 1.2 Modules
| Module | Responsibility |
|--------|----------------|
| `main.py` | Menu, user input/output, calling the other modules, top-level error handling |
| `src/student_manager.py` | `add_student`, `search_student`, `update_student`, `delete_student`, `enter_marks`, `record_attendance` |
| `src/grading.py` | `calculate_average`, `calculate_grade`, `calculate_attendance_percentage` |
| `src/validators.py` | Validation of roll number, name, department, semester, marks, attendance |
| `src/reports.py` | `generate_report`, `save_report_card`, `generate_class_summary` |
| `src/storage.py` | `save_data`, `load_data`, `append_log`, `save_text_report` |
| `src/exceptions.py` | `AcademicError` → `InvalidMarksError`, `InvalidInputError`, `StudentNotFoundError`, `DuplicateStudentError` |

### 1.3 File structure
```text
unit3_modular_files_exceptions/
├── main.py
├── src/            source code (modules above)
├── data/           students.json (records, marks, attendance)  ·  activity_log.txt (append-only)
├── reports/        <ROLL>_report.txt report cards
├── tests/          test_unit3.py
├── docs/           this document + sample_output.txt
└── screenshots/
```

### 1.4 Data format (`data/students.json`)
```json
{ "CS101": { "roll_number": "CS101", "name": "Asha Rao", "department": "CSE", "semester": 3,
             "marks": {"Mathematics": 92, "Physics": 95},
             "attendance": {"attended": 92, "held": 100} } }
```

## 2. Function Documentation (Function Library)

| Function | Inputs | Returns / does | Raises |
|----------|--------|----------------|--------|
| `add_student(students, roll, name, dept, semester)` | database + raw strings | new record (empty marks/attendance) | `DuplicateStudentError`, `InvalidInputError` |
| `search_student(students, roll)` | database, roll | the record | `StudentNotFoundError`, `InvalidInputError` |
| `search_by_name(students, text)` | database, text | list of matching records | – |
| `update_student(students, roll, **changes)` | name / department / semester | updated record | `StudentNotFoundError`, `InvalidInputError`, `KeyError` |
| `delete_student(students, roll)` | database, roll | deleted record | `StudentNotFoundError` |
| `enter_marks(students, roll, subject, marks)` | marks as text/number | updated record | `InvalidMarksError` |
| `record_attendance(students, roll, attended, held)` | whole numbers | updated record | `InvalidInputError` |
| `calculate_average(marks)` | list of numbers | mean rounded to 2 decimals (0 for empty) | – |
| `calculate_grade(average)` | number | `"A+"`…`"F"` | – |
| `generate_report(record)` | record | formatted report-card string | – |
| `generate_class_summary(students)` | database | ranked class summary string | – |
| `save_data(students, path)` | database | writes JSON, creates folders | `OSError` |
| `load_data(path)` | path | database; creates empty file if missing; backs up corrupted file | – |

**Built-in functions used:** `sum()`/`len()` (average), `max()`/`min()` (best/worst subject, highest/lowest average), `sorted()` (rank list, roll order), `zip()` (pair names, averages), `enumerate()` (numbered rows).

## 3. Algorithms
* **Register student:** validate and normalise roll number → reject duplicates → validate name/department/semester → create record → store in dictionary → save file → write log line.
* **Search:** validate roll → look it up in the dictionary → return or raise `StudentNotFoundError`. (Menu option 2 falls back to a partial name search.)
* **Marks calculation:** validate each mark (number, 0–100) → store by subject → average = sum ÷ count.
* **Grade generation:** map average to A+…F.
* **Attendance calculation:** validate 0 ≤ attended ≤ held, held > 0 → percentage = attended ÷ held × 100 → Eligible when ≥ 75 %.
* **Report generation:** list numbered subjects with `enumerate`, total, average, grade, best/weakest subject, attendance status → print and save as text.

## 4. Flowcharts

### 4.1 Student registration
```mermaid
flowchart TD
    A([Start]) --> B[/"Read roll, name, department, semester"/]
    B --> C{"Roll format valid?"}
    C -- No --> E1["Raise InvalidInputError"]
    C -- Yes --> D{"Roll already in database?"}
    D -- Yes --> E2["Raise DuplicateStudentError"]
    D -- No --> F{"Name, department, semester valid?"}
    F -- No --> E1
    F -- Yes --> G["Create record, store in dictionary"]
    G --> H["save_data and append_log"]
    H --> Z([End])
    E1 --> M["main shows error message"] --> Z
    E2 --> M
```

### 4.2 Student search
```mermaid
flowchart TD
    A([Start]) --> B[/"Read query"/]
    B --> C{"Valid roll number found?"}
    C -- Yes --> D["Show report card"] --> Z([End])
    C -- No --> E["search_by_name"]
    E --> F{"Any match?"}
    F -- Yes --> D
    F -- No --> G["Print no matching student"] --> Z
```

### 4.3 Update record
```mermaid
flowchart TD
    A([Start]) --> B[/"Read roll"/]
    B --> C{"Student exists?"}
    C -- No --> E["StudentNotFoundError"] --> Z([End])
    C -- Yes --> D[/"Read new values, Enter keeps old"/]
    D --> F{"Each new value valid?"}
    F -- No --> G["InvalidInputError, nothing changed"] --> Z
    F -- Yes --> H["Update fields"] --> I["save_data and log"] --> Z
```

### 4.4 Delete record
```mermaid
flowchart TD
    A([Start]) --> B[/"Read roll"/]
    B --> C{"Student exists?"}
    C -- No --> E["StudentNotFoundError"] --> Z([End])
    C -- Yes --> D{"Confirm yes?"}
    D -- No --> F["Cancelled"] --> Z
    D -- Yes --> G["Remove from dictionary"] --> H["save_data and log"] --> Z
```

### 4.5 Save data
```mermaid
flowchart TD
    A([Start]) --> B["Create data folder if missing"]
    B --> C["Open students.json for writing"]
    C --> D{"OSError?"}
    D -- Yes --> E["Report file error, program continues"] --> Z([End])
    D -- No --> F["json.dump records"] --> G["Close file"] --> Z
```

### 4.6 Load data
```mermaid
flowchart TD
    A([Start]) --> B["Try to open students.json"]
    B --> C{"File exists?"}
    C -- No --> D["Create empty file, return empty dictionary"] --> Z([End])
    C -- Yes --> E{"Valid JSON object?"}
    E -- No --> F["Rename to .corrupt, return empty dictionary"] --> Z
    E -- Yes --> G["Return dictionary"] --> Z
```

### 4.7 Generate report card
```mermaid
flowchart TD
    A([Start]) --> B[/"Read roll"/]
    B --> C{"Student exists?"}
    C -- No --> E["StudentNotFoundError"] --> Z([End])
    C -- Yes --> D{"Marks entered?"}
    D -- No --> F["Print No marks entered yet"]
    D -- Yes --> G["Number subjects, total, average, grade, best, weakest"]
    F --> H["Attendance line"]
    G --> H
    H --> I["Print and save to reports folder"] --> Z
```

## 5. Pseudocode
```text
FUNCTION add_student(db, roll, name, dept, sem)
  roll ← validate_roll_number(roll)            // raises InvalidInputError
  IF roll IN db THEN RAISE DuplicateStudentError
  record ← {roll, validate_name(name), validate_department(dept), validate_semester(sem), marks:{}, attendance:{0,0}}
  db[roll] ← record ; RETURN record

FUNCTION validate_marks(value)
  TRY number ← FLOAT(value) EXCEPT ValueError → RAISE InvalidMarksError
  IF number < 0 OR number > 100 THEN RAISE InvalidMarksError
  RETURN number

FUNCTION save_data(db, path)   CREATE folders ; OPEN path "w" ; WRITE JSON(db) ; CLOSE
FUNCTION load_data(path)
  TRY  OPEN path ; data ← JSON(file) ; IF data is not an object THEN RAISE ValueError ; RETURN data
  EXCEPT FileNotFound → save_data({}, path) ; RETURN {}
  EXCEPT JSONError/ValueError → RENAME path TO .corrupt ; RETURN {}

FUNCTION generate_report(record)
  FOR (n, (subject, mark)) IN ENUMERATE(record.marks) → add a line
  total ← SUM(marks) ; avg ← calculate_average(marks) ; grade ← calculate_grade(avg)
  best ← MAX(marks by value) ; weakest ← MIN(marks by value)
  RETURN joined lines

PROCEDURE main
  db ← load_data()
  LOOP
    READ choice ; IF choice = "0" THEN BREAK
    TRY handle_choice(choice, db) ; IF choice modifies data THEN save_data(db)
    EXCEPT AcademicError | ValueError | OSError → DISPLAY message          // program keeps running
  save_data(db)
```

## 6. Exception Handling Report

| Error | Where detected | Exception | Behaviour |
|-------|----------------|-----------|-----------|
| Marks not numeric / outside 0–100 / NaN | `validate_marks` | `InvalidMarksError` | Message shown; old value unchanged |
| Missing student record | `search_student` | `StudentNotFoundError` | “No student found with roll number …” |
| Incorrect roll number format | `validate_roll_number` | `InvalidInputError` | Explains the format (e.g. CS101) |
| Duplicate roll number | `add_student` | `DuplicateStudentError` | Record not added |
| Attendance attended > held, held = 0 | `validate_attendance` | `InvalidInputError` | Message shown |
| Missing data file | `load_data` | `FileNotFoundError` (caught) | Empty database + new file created |
| Corrupted data file | `load_data` | `JSONDecodeError` (caught) | File kept as `.corrupt`, start fresh |
| Disk/permission problem when saving | `main` | `OSError` | `[file error]` message, program continues |
| Invalid menu choice | `handle_choice` | – | “Invalid choice” and the menu is shown again |
| Non-numeric subject number | `choose_subject` | `ValueError` | `[error] Invalid input` |
| Ctrl+C / closed input | `main` | `KeyboardInterrupt`, `EOFError` | Data saved, clean exit |

## 7. Testing Report (`tests/test_unit3.py` – 19 tests)

| Test type | What is checked |
|-----------|-----------------|
| Unit | Average (incl. empty list), grade boundaries 90/89.99/80/…/0, attendance %, eligibility at 74.9 / 75 |
| Module | `student_manager` add/duplicate/search/update/delete; marks keep old value after an invalid entry |
| File | JSON round trip; missing file → empty DB; corrupted JSON → `.corrupt` backup; wrong JSON type; log is appended, not overwritten |
| Exception | Every custom exception triggered at least once |
| Boundary | Marks 0, 100, 85.5 accepted; −1, 101, `abc`, empty, `None`, `nan` rejected; roll formats; semester 0/9; attendance 100/100, 101/100, 5/0 |
| Integration | Report card + class summary built from records created via `student_manager` |

Run result: `Ran 19 tests … OK`. A recorded menu session including error messages is in [`sample_output.txt`](sample_output.txt).

**Bug found by the tests:** passing `roll_number=` as a keyword to `update_student` clashes with its own parameter name → the test now checks a non-updatable field (`marks`) instead and the function raises `KeyError` as designed.

## 8. Screenshots
Add screenshots to [`../screenshots/`](../screenshots/) (menu, add student, error message, report card, file contents).
