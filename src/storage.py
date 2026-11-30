"""File handling: permanent storage of students (JSON) and an append-only activity log."""
import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"
DATA_FILE = DATA_DIR / "students.json"
LOG_FILE = DATA_DIR / "activity_log.txt"


def save_data(students, filepath=DATA_FILE):
    """Write all student records to a JSON file (creates folders/file if needed).

    Raises OSError if the file cannot be written (caller decides how to react).
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(students, file, indent=4)
    return filepath


def load_data(filepath=DATA_FILE):
    """Read student records from disk.

    * Missing file    -> create an empty data file and return {}
    * Corrupted JSON  -> keep the broken file as .corrupt backup and return {}
    """
    filepath = Path(filepath)
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError("Top-level JSON value must be an object.")
        return data
    except FileNotFoundError:
        print(f"[info] '{filepath.name}' not found. Starting with an empty database.")
        save_data({}, filepath)
        return {}
    except (json.JSONDecodeError, ValueError):
        backup = filepath.with_suffix(".corrupt")
        filepath.replace(backup)
        print(f"[warning] '{filepath.name}' was corrupted. Backed up as '{backup.name}'. Starting fresh.")
        return {}


def append_log(action, details="", filepath=LOG_FILE):
    """Append one timestamped line to the activity log (never overwrites)."""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filepath, "a", encoding="utf-8") as file:
        file.write(f"{stamp} | {action:<16} | {details}\n")


def save_text_report(filename, text, folder=REPORT_DIR):
    """Save a report (e.g. a report card) as a text file and return its path."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)
    return path
