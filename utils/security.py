import os
from functools import wraps
from flask import abort
from flask_login import current_user

def is_safe_url(target):
    """Ensure redirect URLs are relative and prevent open redirect vulnerabilities."""
    if not target:
        return False
    return not (target.startswith('http://') or target.startswith('https://') or target.startswith('//'))

def verify_submission_ownership(submission, user):
    """
    Server-side authorization check (IDOR Protection - Section 38):
    Verifies if the given user is authorized to view or modify this submission.
    - Students can ONLY access their own submissions.
    - Teachers can ONLY access submissions for courses they teach.
    - Admins can access all submissions.
    """
    if user.is_admin():
        return True
    if user.is_student() and submission.student_id == user.user_id:
        return True
    if user.is_teacher() and submission.assessment.course.teacher_id == user.user_id:
        return True
    return False

def verify_assessment_access(assessment, user):
    """
    Verifies if a user is authorized to interact with an assessment.
    - Teachers can manage assessments in their assigned courses.
    - Students can view assessments for courses they are actively enrolled in.
    - Admins have global access.
    """
    if user.is_admin():
        return True
    if user.is_teacher() and assessment.course.teacher_id == user.user_id:
        return True
    if user.is_student():
        from models import Enrollment
        is_enrolled = Enrollment.query.filter_by(
            student_id=user.user_id,
            course_id=assessment.course_id,
            status='ACTIVE'
        ).first()
        return is_enrolled is not None
    return False
