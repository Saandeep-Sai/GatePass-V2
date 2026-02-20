"""
Approval workflow service.

Simplified workflow:
    Student → HOD approves → QR generated → Security scans
    Faculty → HOD approves → QR generated → Security scans
"""
from datetime import datetime
from app.services import firestore_service as fs
from app.services.qr_service import generate_qr_for_request
from app.models.request_model import request_schema, prioritize_text


def submit_student_request(student_id: str, name: str, reason: str,
                           out_time: str, in_time: str,
                           faculty_id: str = None) -> str:
    """Student submits a permit request → status = pending_hod."""
    data = request_schema(
        requested_by=student_id,
        role='student',
        reason=reason,
        out_time=out_time,
        in_time=in_time,
        faculty_id=faculty_id,
        name=name,
    )
    data['priority'] = prioritize_text(reason)
    return fs.create_request(data)


def submit_faculty_request(faculty_id: str, name: str, reason: str,
                           out_time: str, in_time: str) -> str:
    """Faculty submits a self-request → status = pending_hod."""
    data = request_schema(
        requested_by=faculty_id,
        role='faculty',
        reason=reason,
        out_time=out_time,
        in_time=in_time,
        name=name,
    )
    data['priority'] = prioritize_text(reason)
    return fs.create_request(data)


def hod_approve(request_id: str, hod_id: str) -> bool:
    """HOD approves a request → status = approved, QR generated.
    Works for both student and faculty requests.
    """
    req = fs.get_request(request_id)
    if not req or req.get('status') != 'pending_hod':
        return False

    # Generate QR data
    qr_key, qr_base64 = generate_qr_for_request(
        request_id=request_id,
        user_type=req.get('role', 'unknown'),
    )

    fs.update_request(request_id, {
        'status': 'approved',
        'hod_id': hod_id,
        'hod_approval_timestamp': datetime.now().isoformat(),
        'qr_generated': True,
        'key': qr_key,
        'qr_base64': qr_base64,
        'generated_at': datetime.now().isoformat(),
    })
    return True


def hod_reject(request_id: str, hod_id: str) -> bool:
    """HOD rejects a request."""
    req = fs.get_request(request_id)
    if not req or req.get('status') != 'pending_hod':
        return False

    fs.update_request(request_id, {
        'status': 'rejected',
        'hod_id': hod_id,
        'hod_approval_timestamp': datetime.now().isoformat(),
    })
    return True
