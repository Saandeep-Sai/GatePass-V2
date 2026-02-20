"""
QR code generation and validation service.

QR contains: request_id, user_type, timestamp, HMAC validation token.
Security scans and validates — single-use only.
"""
import hashlib
import hmac
import os
import random
import time
import base64
from io import BytesIO
from datetime import datetime

import qrcode

# Secret for HMAC token generation
QR_SECRET = os.environ.get('QR_SECRET', 'gatepass-qr-secret-change-in-production')


def _generate_hmac_token(request_id: str, user_type: str, timestamp: str) -> str:
    """Generate an HMAC-SHA256 token for QR validation."""
    message = f"{request_id}:{user_type}:{timestamp}"
    return hmac.new(
        QR_SECRET.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()[:16]


def generate_qr_for_request(request_id: str, user_type: str) -> tuple[str, str]:
    """Generate a QR code for an approved request.

    Returns:
        (qr_key, qr_base64): the unique key and the base64-encoded QR image.
    """
    timestamp = datetime.now().isoformat()
    token = _generate_hmac_token(request_id, user_type, timestamp)

    # Create a unique key that also embeds validation data
    qr_key = f"{random.randint(100000, 999999)}-{token}"

    # The QR encodes a JSON-friendly string with all validation fields
    qr_data = f"{request_id}|{user_type}|{timestamp}|{token}"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    img_io = BytesIO()
    img.save(img_io)
    img_io.seek(0)
    qr_base64 = base64.b64encode(img_io.getvalue()).decode('utf-8')

    return qr_key, qr_base64


def validate_qr(qr_data: str) -> dict:
    """Validate a scanned QR code.

    Args:
        qr_data: the raw string decoded from the QR code

    Returns:
        dict with 'success', 'message', and optionally request details.
    """
    from app.services import firestore_service as fs

    try:
        parts = qr_data.split('|')
        if len(parts) != 4:
            return {'success': False, 'message': 'Invalid QR code format'}

        request_id, user_type, timestamp, token = parts

        # Verify HMAC token
        expected_token = _generate_hmac_token(request_id, user_type, timestamp)
        if not hmac.compare_digest(token, expected_token):
            return {'success': False, 'message': 'QR code validation failed — token mismatch'}

        # Fetch the request
        req = fs.get_request(request_id)
        if not req:
            return {'success': False, 'message': 'Request not found'}

        if req.get('status') != 'approved':
            return {'success': False, 'message': 'Request is not approved'}

        if req.get('qr_used'):
            return {'success': False, 'message': 'QR code has already been used'}

        # Mark as used
        now = datetime.now()
        fs.update_request(request_id, {
            'qr_used': True,
            'exit_timestamp': now.isoformat(),
        })

        return {
            'success': True,
            'message': 'QR validated successfully',
            'name': req.get('name', ''),
            'requested_by': req.get('requested_by', ''),
            'role': req.get('role', ''),
            'reason': req.get('reason', ''),
            'exit_timestamp': now.isoformat(),
        }

    except Exception as e:
        return {'success': False, 'message': f'Validation error: {str(e)}'}


def validate_qr_by_key(key: str) -> dict:
    """Validate via the request key (for URL-based scanning).

    Returns:
        dict with 'success', 'message', and optionally request details.
    """
    from app.services import firestore_service as fs

    doc_id, req = fs.find_request_by_key(key)
    if not req:
        return {'success': False, 'message': 'Invalid QR code'}

    if req.get('status') != 'approved':
        return {'success': False, 'message': 'Request is not approved'}

    if req.get('qr_used'):
        return {'success': False, 'message': 'QR code has already been used'}

    now = datetime.now()
    fs.update_request(doc_id, {
        'qr_used': True,
        'exit_timestamp': now.isoformat(),
    })

    return {
        'success': True,
        'message': 'QR validated successfully',
        'name': req.get('name', ''),
        'requested_by': req.get('requested_by', ''),
        'role': req.get('role', ''),
        'reason': req.get('reason', ''),
        'exit_timestamp': now.isoformat(),
    }
