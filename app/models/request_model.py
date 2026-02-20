"""
Permit request model schema.
"""
from datetime import datetime


def request_schema(requested_by: str, role: str, reason: str,
                   out_time: str, in_time: str,
                   faculty_id: str = None, name: str = '') -> dict:
    """Return a Firestore-ready permit request document.

    Args:
        requested_by: user id of the requester
        role: 'student' or 'faculty'
        reason: reason text
        out_time: planned out time
        in_time: planned in time
        faculty_id: assigned faculty id (for student requests)
        name: requester full name
    """
    status = 'pending_hod'  # Both student and faculty go directly to HOD

    return {
        'requested_by': requested_by,
        'name': name,
        'role': role,
        'faculty_id': faculty_id,
        'hod_id': None,
        'reason': reason,
        'out_time': out_time,
        'in_time': in_time,
        'status': status,
        'priority': 'low',
        'datetime': datetime.now().strftime('%d-%m-%Y'),
        'faculty_approval_timestamp': None,
        'hod_approval_timestamp': None,
        'qr_generated': False,
        'qr_used': False,
        'qr_base64': None,
        'key': None,
        'exit_timestamp': None,
        'created_at': datetime.now().isoformat(),
    }


def prioritize_text(text: str) -> str:
    """Keyword-based priority scoring for request reasons."""
    text_lower = text.lower()

    priority_keywords = {
        "urgent": 3, "health": 2, "emergency": 3,
        "family emergency": 2, "personal reasons": 1,
        "vacation": 1, "wedding": 1, "birth of a child": 1,
        "fever": 2, "headache": 2, "stomach pain": 2,
        "educational purposes": 1, "unplanned event": 1,
        "death": 3, "injury": 3, "exam": 3, "education": 3,
    }

    priority_labels = {3: "high", 2: "medium", 1: "low"}
    priority = 1

    for keyword, weight in priority_keywords.items():
        if keyword in text_lower:
            priority = max(priority, weight)

    return priority_labels[priority]
