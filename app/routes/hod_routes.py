"""
HOD routes — dashboard, approve/reject requests, view all records.

HOD is the sole approver for both student and faculty requests.
QR validation is handled by Security, not HOD.
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from datetime import datetime
from app.utils.decorators import login_required, role_required
from app.services import firestore_service as fs
from app.services.approval_service import hod_approve, hod_reject

hod_bp = Blueprint('hod', __name__)


@hod_bp.route('/', methods=['GET'])
@login_required
@role_required('hod')
def dashboard():
    """HOD dashboard — pending approvals, all records."""
    current_date = datetime.now().strftime('%d-%m-%Y')

    # All pending_hod requests (both student and faculty)
    pending_requests = fs.get_requests_by_field('status', 'pending_hod')

    # Sort by priority (high first)
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    pending_requests.sort(key=lambda r: priority_order.get(r.get('priority', 'low'), 2))

    # All approved requests
    all_approved = fs.get_requests_by_field('status', 'approved')
    approved_today = [r for r in all_approved if r.get('datetime') == current_date]

    # All rejected requests
    all_rejected = fs.get_requests_by_field('status', 'rejected')
    rejected_today = [r for r in all_rejected if r.get('datetime') == current_date]

    # Stats
    total_faculty = len(fs.get_all_docs('faculty'))
    total_students = len(fs.get_all_docs('students'))

    # Used passes (QR scanned by security)
    used_passes = [r for r in all_approved if r.get('qr_used')]

    return render_template('hod_dashboard.html',
                           pending_requests=pending_requests,
                           approved_today=approved_today,
                           rejected_today=rejected_today,
                           all_approved=all_approved,
                           all_rejected=all_rejected,
                           used_passes=used_passes,
                           total_faculty=total_faculty,
                           total_students=total_students,
                           hod_name=session.get('name', ''))


@hod_bp.route('/approve/<request_id>', methods=['POST'])
@login_required
@role_required('hod')
def approve_request(request_id):
    """HOD approves a request — triggers QR generation."""
    hod_id = session['username']
    if hod_approve(request_id, hod_id):
        flash('Request approved and QR code generated.', 'success')
    else:
        flash('Could not approve this request. It may have already been processed.', 'error')
    return redirect(url_for('hod.dashboard'))


@hod_bp.route('/reject/<request_id>', methods=['POST'])
@login_required
@role_required('hod')
def reject_request(request_id):
    """HOD rejects a request."""
    hod_id = session['username']
    if hod_reject(request_id, hod_id):
        flash('Request rejected.', 'info')
    else:
        flash('Could not reject this request. It may have already been processed.', 'error')
    return redirect(url_for('hod.dashboard'))
