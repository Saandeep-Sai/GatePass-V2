"""
Faculty routes — dashboard, submit own requests, view status.

Faculty no longer approves student requests. Faculty submits their own
permit requests which go directly to the HOD for approval.
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app.utils.decorators import login_required, role_required
from app.services import firestore_service as fs
from app.services.approval_service import submit_faculty_request

faculty_bp = Blueprint('faculty', __name__)


@faculty_bp.route('/', methods=['GET'])
@login_required
@role_required('faculty')
def dashboard():
    """Faculty dashboard — own requests and status tracking."""
    faculty_id = session['username']

    # Get all of this faculty's own requests
    own_requests = fs.get_requests_by_filters([
        ('requested_by', '==', faculty_id),
        ('role', '==', 'faculty'),
    ])

    own_pending = [r for r in own_requests if r['status'] == 'pending_hod']
    own_approved = [r for r in own_requests if r['status'] == 'approved']
    own_rejected = [r for r in own_requests if r['status'] == 'rejected']

    return render_template('faculty_dashboard.html',
                           own_pending=own_pending,
                           own_approved=own_approved,
                           own_rejected=own_rejected,
                           faculty_name=session.get('name', ''))


@faculty_bp.route('/request', methods=['POST'])
@login_required
@role_required('faculty')
def submit_request():
    """Faculty submits their own permit request → pending_hod."""
    faculty_id = session['username']
    name = session.get('name', faculty_id)
    reason = request.form.get('reason', '').strip()
    out_time = request.form.get('out_time', '').strip()
    in_time = request.form.get('in_time', '').strip()

    if not reason or not out_time or not in_time:
        flash('All fields are required.', 'error')
        return redirect(url_for('faculty.dashboard'))

    submit_faculty_request(
        faculty_id=faculty_id,
        name=name,
        reason=reason,
        out_time=out_time,
        in_time=in_time,
    )
    flash('Request submitted successfully! Awaiting HOD approval.', 'success')
    return redirect(url_for('faculty.dashboard'))
