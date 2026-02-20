"""
User model schemas for Student, Faculty, HOD, and Security.
"""


def student_schema(student_id: str, name: str, department: str, year: str,
                   email: str, password_hash: str) -> dict:
    """Return a Firestore-ready student document."""
    return {
        'student_id': student_id,
        'name': name,
        'department': department,
        'year': year,
        'email': email,
        'password': password_hash,
    }


def faculty_schema(faculty_id: str, name: str, department: str,
                   email: str, password_hash: str) -> dict:
    """Return a Firestore-ready faculty document."""
    return {
        'faculty_id': faculty_id,
        'name': name,
        'department': department,
        'email': email,
        'password': password_hash,
    }


def hod_schema(hod_id: str, name: str, department: str,
               email: str, password_hash: str) -> dict:
    """Return a Firestore-ready HOD document."""
    return {
        'hod_id': hod_id,
        'name': name,
        'department': department,
        'email': email,
        'password': password_hash,
    }


def security_schema(security_id: str, name: str,
                    email: str, password_hash: str) -> dict:
    """Return a Firestore-ready security document."""
    return {
        'security_id': security_id,
        'name': name,
        'email': email,
        'password': password_hash,
    }
