"""
Authentication routes — login, logout.
Supports Student, Faculty, HOD, and Security roles.
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.services import firestore_service as fs
from app.utils.auth_utils import check_password, clear_session

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/', methods=['GET', 'POST'])
def login():
    """Unified login page for Student, Faculty, HOD, Security."""
    # If already logged in, redirect to dashboard
    if session.get('role'):
        role = session['role']
        if role == 'student':
            return redirect(url_for('student.dashboard'))
        elif role == 'faculty':
            return redirect(url_for('faculty.dashboard'))
        elif role == 'hod':
            return redirect(url_for('hod.dashboard'))
        elif role == 'security':
            return redirect(url_for('security.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        login_type = request.form.get('login_type', '')

        if not username or not password or not login_type:
            flash('All fields are required.', 'error')
            return redirect(url_for('auth.login'))

        # Determine collection and ID field based on role
        role_config = {
            'student': ('students', 'student_id'),
            'faculty': ('faculty', 'faculty_id'),
            'hod': ('hod', 'hod_id'),
            'security': ('security', 'security_id'),
        }

        if login_type not in role_config:
            flash('Invalid login type.', 'error')
            return redirect(url_for('auth.login'))

        collection, id_field = role_config[login_type]
        doc_id, user_data = fs.find_user(collection, id_field, username)

        if user_data and check_password(password, user_data.get('password', '')):
            session['username'] = username
            session['role'] = login_type
            session['name'] = user_data.get('name', username)
            session['department'] = user_data.get('department', '')
            session['doc_id'] = doc_id

            if login_type == 'student':
                return redirect(url_for('student.dashboard'))
            elif login_type == 'faculty':
                return redirect(url_for('faculty.dashboard'))
            elif login_type == 'hod':
                return redirect(url_for('hod.dashboard'))
            elif login_type == 'security':
                return redirect(url_for('security.dashboard'))
        else:
            flash('Invalid username or password.', 'error')
            return redirect(url_for('auth.login'))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    """Clear session and redirect to login."""
    clear_session()
    return redirect(url_for('auth.login'))
