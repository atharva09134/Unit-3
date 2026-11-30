"""Custom exceptions so that every kind of error can be handled precisely."""


class AcademicError(Exception):
    """Base class for all application-specific errors."""


class InvalidMarksError(AcademicError):
    """Raised when marks are not a number between 0 and 100."""


class InvalidInputError(AcademicError):
    """Raised for invalid roll numbers, names, attendance values, etc."""


class StudentNotFoundError(AcademicError):
    """Raised when a roll number does not exist in the records."""


class DuplicateStudentError(AcademicError):
    """Raised when adding a roll number that already exists."""
