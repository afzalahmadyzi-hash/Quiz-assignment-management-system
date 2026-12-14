from functools import wraps
from flask import abort, flash, redirect, url_for, request
from flask_login import current_user

def role_required(*allowed_roles):
    """Decorator to enforce role-based access control (RBAC)."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login', next=request.url))
            if current_user.role not in allowed_roles:
                flash('Access denied: You do not have permission to view this resource.', 'danger')
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    """Decorator requiring ADMIN role."""
    return role_required('ADMIN')(f)

def teacher_required(f):
    """Decorator requiring TEACHER role."""
    return role_required('TEACHER')(f)

def student_required(f):
    """Decorator requiring STUDENT role."""
    return role_required('STUDENT')(f)
