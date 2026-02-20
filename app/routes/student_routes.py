"""
Student routes — dashboard, submit request, view QR.

Workflow: Student submits → pending_hod → HOD approves → QR generated → Security scans.
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app.utils.decorators import login_required, role_required
from app.services import firestore_service as fs
from app.services.approval_service import submit_student_request

student_bp = Blueprint('student', __name__)


@student_bp.route('/', methods=['GET'])
@login_required
@role_required('student')
def dashboard():
    """Student dashboard — view requests and their statuses."""
    student_id = session['username']

    # Get all requests by this student
    requests_list = fs.get_requests_by_field('requested_by', student_id)

    # Separate by status
    pending = [r for r in requests_list if r['status'] == 'pending_hod']
    approved = [r for r in requests_list if r['status'] == 'approved']
    rejected = [r for r in requests_list if r['status'] == 'rejected']

    return render_template('student_dashboard.html',
                           pending=pending,
                           approved=approved,
                           rejected=rejected,
                           student_name=session.get('name', ''))


@student_bp.route('/request', methods=['POST'])
@login_required
@role_required('student')
def submit_request():
    """Submit a new permit request → pending_hod (goes directly to HOD)."""
    student_id = session['username']
    name = session.get('name', student_id)
    reason = request.form.get('reason', '').strip()
    out_time = request.form.get('out_time', '').strip()
    in_time = request.form.get('in_time', '').strip()

    if not reason or not out_time or not in_time:
        flash('All fields are required.', 'error')
        return redirect(url_for('student.dashboard'))

    submit_student_request(
        student_id=student_id,
        name=name,
        reason=reason,
        out_time=out_time,
        in_time=in_time,
    )
    flash('Request submitted successfully! Awaiting HOD approval.', 'success')
    return redirect(url_for('student.dashboard'))


@student_bp.route('/qr/<request_id>')
@login_required
@role_required('student')
def view_qr(request_id):
    """View QR code for an approved request (JSON response for AJAX)."""
    req = fs.get_request(request_id)
    if not req:
        return jsonify({'error': 'Request not found'}), 404

    # Verify ownership
    if req.get('requested_by') != session['username']:
        return jsonify({'error': 'Unauthorized'}), 403

    if req.get('status') != 'approved':
        return jsonify({'error': 'Request not yet approved'}), 400

    return jsonify({
        'qr_base64': req.get('qr_base64', ''),
        'key': req.get('key', ''),
    })
