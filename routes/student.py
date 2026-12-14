from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Course, Assessment, Submission, Enrollment
from utils.decorators import student_required
from datetime import datetime, timezone

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    # Enrolled courses
    enrollments = Enrollment.query.filter_by(student_id=current_user.user_id, status='ACTIVE').all()
    enrolled_course_ids = [e.course_id for e in enrollments]

    total_courses = len(enrollments)

    # All assessments in enrolled courses
    assessments = Assessment.query.filter(
        Assessment.course_id.in_(enrolled_course_ids),
        Assessment.status.in_(['PUBLISHED', 'ACTIVE'])
    ).order_by(Assessment.deadline.asc()).all() if enrolled_course_ids else []

    # Student submissions
    student_submissions = Submission.query.filter_by(student_id=current_user.user_id).all()
    submitted_assessment_ids = {s.assessment_id for s in student_submissions}

    active_assignments = sum(
        1 for a in assessments
        if a.assessment_type == 'ASSIGNMENT'
        and a.assessment_id not in submitted_assessment_ids
        and a.assignment_status_for() == 'Assigned'
    )
    active_quizzes = sum(
        1 for a in assessments
        if a.assessment_type == 'QUIZ'
        and a.assessment_id not in submitted_assessment_ids
        and a.is_available_to_students()
    )
    pending_submissions = sum(1 for a in assessments if a.assessment_id not in submitted_assessment_ids)
    completed_assessments = len(submitted_assessment_ids)

    # Upcoming deadlines
    now = datetime.now(timezone.utc)
    upcoming_deadlines = [a for a in assessments if (a.deadline.tzinfo or a.deadline.replace(tzinfo=timezone.utc)) >= now][:5]

    # Map submission info per assessment
    sub_map = {s.assessment_id: s for s in student_submissions}
    assessment_items = []
    for assess in assessments:
        sub = sub_map.get(assess.assessment_id)
        assessment_items.append({
            'assessment': assess,
            'submission': sub,
            'status_label': (
                assess.assignment_status_for(sub)
                if assess.is_assignment
                else (sub.status if sub else ('Upcoming' if assess.is_not_started() else 'Available'))
            )
        })

    return render_template('student/dashboard.html',
                           total_courses=total_courses,
                           active_assignments=active_assignments,
                           active_quizzes=active_quizzes,
                           pending_submissions=pending_submissions,
                           completed_assessments=completed_assessments,
                           upcoming_deadlines=upcoming_deadlines,
                           assessment_items=assessment_items)

@student_bp.route('/courses')
@login_required
@student_required
def courses():
    enrollments = Enrollment.query.filter_by(student_id=current_user.user_id, status='ACTIVE').all()
    return render_template('student/courses.html', enrollments=enrollments)

@student_bp.route('/history')
@login_required
@student_required
def history():
    submissions = Submission.query.filter_by(student_id=current_user.user_id).order_by(Submission.submitted_at.desc()).all()
    return render_template('student/history.html', submissions=submissions)
