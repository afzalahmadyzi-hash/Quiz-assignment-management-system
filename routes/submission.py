import os
import json
from datetime import datetime, timezone
from flask import Blueprint, render_template, request, flash, redirect, url_for, send_from_directory, current_app, abort, jsonify
from flask_login import login_required, current_user
from models import db, Assessment, Submission, Grade, ActivityLog, Warning, QuizQuestion
from utils.security import verify_submission_ownership
from utils.decorators import teacher_required, student_required
from utils.file_handler import save_upload
from services.submission_service import SubmissionService
from services.grading_service import GradingService
from services.activity_service import ActivityService

submission_bp = Blueprint('submission', __name__, url_prefix='/submission')

@submission_bp.route('/upload/<int:assessment_id>', methods=['POST'])
@login_required
@student_required
def upload_assignment(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if assessment.assessment_type != 'ASSIGNMENT':
        flash("File upload is only for assignments.", 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    now = datetime.now(timezone.utc)
    start = assessment.start_time
    deadline = assessment.deadline
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)
    if now < start:
        flash("This assignment is not available until its start date.", 'warning')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))
    if now > deadline and not assessment.allow_late_submissions:
        flash(
            "The submission deadline has passed. Late submissions are not allowed for this assignment.",
            'warning'
        )
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    if 'submission_file' not in request.files or not request.files['submission_file'].filename:
        flash("Please select a valid PDF or DOCX file to submit.", 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    file_obj = request.files['submission_file']
    try:
        custom_pfx = f"{current_user.registration_number or current_user.user_id}"
        stored_path = save_upload(file_obj, subfolder='submissions', custom_prefix=custom_pfx)
    except ValueError as e:
        flash(str(e), 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    submission, err = SubmissionService.submit_work(
        assessment_id=assessment_id,
        student_id=current_user.user_id,
        file_path=stored_path,
        is_auto_submit=False
    )

    if err:
        flash(err, 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    status_msg = "LATE submission recorded." if submission.is_late else "Submitted successfully on time."
    flash(f"Submission recorded! Status: {submission.status} ({status_msg})", 'success')

    # Log submission event
    ActivityService.log_event(
        student_id=current_user.user_id,
        assessment_id=assessment_id,
        event_type='SUBMISSION',
        description=f"Assignment submitted: {stored_path} (Late: {submission.is_late})",
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string
    )

    return redirect(url_for('assessment.detail', assessment_id=assessment_id))

@submission_bp.route('/quiz-submit/<int:assessment_id>', methods=['POST'])
@login_required
@student_required
def quiz_submit(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if assessment.assessment_type != 'QUIZ':
        abort(400)
    answers_payload = request.form.get('quiz_answers')
    is_auto = request.form.get('is_auto_submit') == '1'

    submission, err = SubmissionService.submit_work(
        assessment_id=assessment_id,
        student_id=current_user.user_id,
        quiz_answers=answers_payload,
        is_auto_submit=is_auto
    )

    if err:
        flash(err, 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    ActivityService.log_event(
        student_id=current_user.user_id,
        assessment_id=assessment_id,
        event_type='SUBMISSION',
        description=f"Quiz submitted (Auto-submit: {is_auto})",
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string
    )

    flash(f"Quiz completed! Submission recorded with status: {submission.status}.", 'success')
    return redirect(url_for('assessment.detail', assessment_id=assessment_id))

@submission_bp.route('/quiz-answer/<int:assessment_id>', methods=['POST'])
@login_required
@student_required
def save_quiz_answer(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if not assessment.is_quiz:
        return jsonify({'success': False, 'error': 'Not a quiz'}), 400
    data = request.get_json(silent=True) or {}
    question_id = str(data.get('question_id', ''))
    answer = str(data.get('answer', '')).upper()
    question = db.session.get(QuizQuestion, int(question_id)) if question_id.isdigit() else None
    if not question or question.assessment_id != assessment_id or answer not in {'A', 'B', 'C', 'D'}:
        return jsonify({'success': False, 'error': 'Invalid question or answer'}), 400

    draft = Submission.query.filter_by(
        assessment_id=assessment_id,
        student_id=current_user.user_id,
        status='IN_PROGRESS'
    ).order_by(Submission.attempt_number.desc()).first()
    if not draft:
        return jsonify({'success': False, 'error': 'Quiz attempt not found'}), 409
    try:
        answers = json.loads(draft.quiz_answers or '{}')
    except (TypeError, ValueError):
        answers = {}
    answers[question_id] = answer
    draft.quiz_answers = json.dumps(answers)
    db.session.commit()
    return jsonify({'success': True, 'saved': answer})

@submission_bp.route('/<int:submission_id>')
@login_required
def detail(submission_id):
    submission = Submission.query.get_or_404(submission_id)
    if not verify_submission_ownership(submission, current_user):
        flash("You are not authorized to view this submission.", 'danger')
        abort(403)

    queue = []
    current_position = None
    previous_submission = None
    next_submission = None
    if current_user.is_teacher():
        from models import Course
        assessment_filter = request.args.get('assessment_id', type=int)
        status_filter = request.args.get('status')
        queue_query = Submission.query.join(
            Assessment, Submission.assessment_id == Assessment.assessment_id
        ).filter(Assessment.teacher_id == current_user.user_id)
        if assessment_filter:
            queue_query = queue_query.filter(Submission.assessment_id == assessment_filter)
        if status_filter:
            queue_query = queue_query.filter(Submission.status == status_filter)
        queue = queue_query.order_by(
            Submission.submitted_at.asc(), Submission.submission_id.asc()
        ).all()
        current_position = next(
            (index for index, item in enumerate(queue) if item.submission_id == submission_id),
            None
        )
        if current_position is not None:
            after = queue[current_position + 1:]
            before = list(reversed(queue[:current_position]))
            next_submission = next((item for item in after if item.marks is None), None) or (after[0] if after else None)
            previous_submission = next((item for item in before if item.marks is None), None) or (before[0] if before else None)

    return render_template(
        'submission/detail.html',
        submission=submission,
        submission_position=(current_position + 1) if current_position is not None else None,
        submission_total=len(queue),
        previous_submission=previous_submission,
        next_submission=next_submission,
        grading_assessment_id=request.args.get('assessment_id', type=int),
        grading_status=request.args.get('status')
    )

@submission_bp.route('/<int:submission_id>/grade', methods=['POST'])
@login_required
@teacher_required
def grade(submission_id):
    submission = Submission.query.get_or_404(submission_id)
    if not verify_submission_ownership(submission, current_user):
        abort(403)

    marks = request.form.get('marks')
    feedback = request.form.get('feedback', '').strip()
    queue_args = {
        'assessment_id': request.form.get('queue_assessment_id', type=int),
        'status': request.form.get('queue_status') or None,
    }

    if marks is None or marks == '':
        flash("Marks cannot be empty.", 'danger')
        return redirect(url_for('submission.detail', submission_id=submission_id, **queue_args))

    try:
        marks_val = float(marks)
    except ValueError:
        flash("Marks must be a valid number.", 'danger')
        return redirect(url_for('submission.detail', submission_id=submission_id, **queue_args))

    graded_sub, err = GradingService.grade_submission(
        submission_id=submission_id,
        teacher_id=current_user.user_id,
        marks=marks_val,
        feedback=feedback
    )

    if err:
        flash(err, 'danger')
    else:
        flash(f"Grade recorded successfully! Marks: {marks_val}/{submission.assessment.total_marks}", 'success')

    return redirect(url_for('submission.detail', submission_id=submission_id, **queue_args))

@submission_bp.route('/<int:submission_id>/download')
@login_required
def download_file(submission_id):
    submission = Submission.query.get_or_404(submission_id)
    if not verify_submission_ownership(submission, current_user):
        abort(403)

    if not submission.file_path:
        flash("No file was submitted for this entry.", 'warning')
        return redirect(url_for('submission.detail', submission_id=submission_id))

    upload_folder = current_app.config['UPLOAD_FOLDER']
    directory = os.path.dirname(os.path.join(upload_folder, submission.file_path))
    filename = os.path.basename(submission.file_path)

    return send_from_directory(directory, filename, as_attachment=True)

# -----------------------------------------------------------------------------
# ACADEMIC INTEGRITY REAL-TIME MONITORING API ENDPOINTS
# -----------------------------------------------------------------------------

@submission_bp.route('/log-event', methods=['POST'])
@login_required
@student_required
def log_event_api():
    """
    Receives JSON monitoring event from assessment JavaScript runtime
    (TAB_SWITCH, WINDOW_BLUR, COPY_ATTEMPT, FULLSCREEN_EXIT, etc.)
    """
    data = request.get_json(silent=True) or {}
    assessment_id = data.get('assessment_id')
    event_type = data.get('event_type')
    description = data.get('description', '')

    if not assessment_id or not event_type:
        return jsonify({'success': False, 'error': 'Missing parameters'}), 400

    log = ActivityService.log_event(
        student_id=current_user.user_id,
        assessment_id=int(assessment_id),
        event_type=event_type,
        description=description,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string
    )

    return jsonify({'success': True, 'log_id': log.log_id})

@submission_bp.route('/record-warning', methods=['POST'])
@login_required
@student_required
def record_warning_api():
    """
    Records an integrity warning and returns updated warning count.
    """
    data = request.get_json(silent=True) or {}
    assessment_id = data.get('assessment_id')
    warning_type = data.get('warning_type', 'GENERAL_WARNING')
    message = data.get('warning_message', 'Assessment rule triggered.')

    if not assessment_id:
        return jsonify({'success': False, 'error': 'Missing assessment_id'}), 400

    assessment = Assessment.query.get_or_404(int(assessment_id))
    if not assessment.is_quiz:
        return jsonify({'success': False, 'error': 'Warnings are only supported for quizzes'}), 400
    draft = Submission.query.filter_by(
        assessment_id=assessment.assessment_id,
        student_id=current_user.user_id,
        status='IN_PROGRESS'
    ).order_by(Submission.attempt_number.desc()).first()
    if not draft:
        return jsonify({'success': False, 'error': 'Quiz attempt not found'}), 409

    warning, count = ActivityService.record_warning(
        student_id=current_user.user_id,
        assessment_id=int(assessment_id),
        warning_type=warning_type,
        warning_message=message
    )

    draft.warning_count = count
    terminated = count >= assessment.max_warnings if assessment.max_warnings else False
    if terminated:
        SubmissionService.terminate_quiz(
            draft,
            f"Quiz terminated after reaching the maximum warning limit ({assessment.max_warnings}).",
            count
        )
    else:
        db.session.commit()

    return jsonify({
        'success': True,
        'warning_id': warning.warning_id,
        'warning_count': count,
        'message': message,
        'terminated': terminated,
        'max_warnings': assessment.max_warnings
    })
