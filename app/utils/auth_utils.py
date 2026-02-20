"""
Authentication utilities — password hashing and session helpers.
"""
import bcrypt
from flask import session, redirect, url_for


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def check_password(password: str, hashed: str) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def get_current_user() -> dict | None:
    """Return current logged-in user info from session, or None."""
    if 'username' in session and 'role' in session:
        return {
            'username': session['username'],
            'role': session['role'],
            'name': session.get('name', ''),
        }
    return None


def clear_session():
    """Clear all session data."""
    session.pop('username', None)
    session.pop('role', None)
    session.pop('name', None)
    session.pop('department', None)
