"""
Security routes — QR code scanning and validation.

Security personnel scan QR codes at the gate to verify approved passes.
Once scanned, the pass is marked as used.
"""
from flask import Blueprint, render_template, request, session, flash, jsonify
from app.utils.decorators import login_required, role_required
from app.services import firestore_service as fs
from app.services.qr_service import validate_qr, validate_qr_by_key

security_bp = Blueprint('security', __name__)


@security_bp.route('/', methods=['GET'])
@login_required
@role_required('security')
def dashboard():
    """Security dashboard — QR scanning and recent scan history."""
    # Get recently used passes for the scan log
    all_approved = fs.get_requests_by_field('status', 'approved')
    used_passes = [r for r in all_approved if r.get('qr_used')]

    # Sort by exit_timestamp descending (most recent first)
    used_passes.sort(
        key=lambda r: r.get('exit_timestamp', ''),
        reverse=True
    )

    return render_template('security_dashboard.html',
                           used_passes=used_passes,
                           security_name=session.get('name', ''))


@security_bp.route('/validate-qr', methods=['POST'])
@login_required
@role_required('security')
def validate_qr_route():
    """Security validates a scanned QR code.
    Accepts either raw QR data (from camera) or a key (manual entry).
    """
    qr_data = request.form.get('qr_data', '').strip()
    qr_key = request.form.get('qr_key', '').strip()

    if qr_data:
        result = validate_qr(qr_data)
    elif qr_key:
        result = validate_qr_by_key(qr_key)
    else:
        result = {'success': False, 'message': 'No QR data provided'}

    return jsonify(result)
