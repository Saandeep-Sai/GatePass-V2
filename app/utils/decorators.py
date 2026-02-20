"""
Route decorators for role-based access control.
"""
from functools import wraps
from flask import session, redirect, url_for, abort, flash


def login_required(f):
    """Redirect to login if user is not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'username' not in session or 'role' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def role_required(role):
    """Validate that current session role matches the required role.
    Prevents direct URL role bypass.
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if 'role' not in session:
                flash('Please log in to access this page.', 'error')
                return redirect(url_for('auth.login'))
            if session['role'] != role:
                abort(403)
            return f(*args, **kwargs)
        return decorated
    return decorator
