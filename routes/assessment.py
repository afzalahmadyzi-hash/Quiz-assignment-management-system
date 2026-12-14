import os
from datetime import datetime, timezone, timedelta
from flask import Blueprint, render_template, request, flash, redirect, url_for, send_from_directory, current_app, abort
from flask_login import login_required, current_user
from models import db, Course, Assessment, Submission, Enrollment, QuizQuestion
from utils.decorators import role_required, teacher_required, student_required
from utils.security import verify_assessment_access
from utils.file_handler import save_upload, delete_upload
from services.assessment_service import AssessmentService

assessment_bp = Blueprint('assessment', __name__, url_prefix='/assessment')

@assessment_bp.route('/create', methods=['GET', 'POST'])
@login_required
@teacher_required
def create():
    teacher_courses = Course.query.filter_by(
        teacher_id=current_user.user_id, status='ACTIVE'
    ).order_by(Course.course_name).all()
    default_type = request.args.get('type', 'ASSIGNMENT').upper()
    default_quiz_type = request.args.get('quiz_type', 'MCQ').upper()
    if default_quiz_type not in {'QUESTION', 'MCQ', 'BOTH'}:
        default_quiz_type = 'MCQ'
    if default_type not in ['ASSIGNMENT', 'QUIZ']:
        default_type = 'ASSIGNMENT'

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        course_id = request.form.get('course_id')
        assessment_type = request.form.get('assessment_type', 'ASSIGNMENT').upper()
        total_marks = request.form.get('total_marks')
        start_time_str = request.form.get('start_time')
        deadline_str = request.form.get('deadline')
        time_limit = request.form.get('time_limit_minutes')
        allowed_attempts = request.form.get('allowed_attempts', 1)
        negative_marking = request.form.get('negative_marking', 0)
        passing_marks = request.form.get('passing_marks')
        max_warnings = request.form.get('max_warnings', 3)
        instructions = request.form.get('instructions', '').strip()
        status = request.form.get('status', 'PUBLISHED')
        quiz_type = request.form.get('quiz_type', 'MCQ').upper()
        availability_mode = request.form.get('availability_mode', 'scheduled')
        allow_late_submissions = request.form.get('allow_late_submissions') == '1'

        if not title or not course_id or not total_marks or not start_time_str or not deadline_str:
            flash("Please fill in all required fields.", 'danger')
            return render_template('assessment/create.html', courses=teacher_courses, default_type=assessment_type, default_quiz_type=default_quiz_type)

        try:
            start_time = datetime.fromisoformat(start_time_str)
            deadline = datetime.fromisoformat(deadline_str)
        except ValueError:
            flash("Invalid date or time format.", 'danger')
            return render_template('assessment/create.html', courses=teacher_courses, default_type=assessment_type, default_quiz_type=default_quiz_type)

        if assessment_type == 'QUIZ':
            if availability_mode == 'publish_now':
                start_time = datetime.now(timezone.utc).replace(tzinfo=None)
                status = 'PUBLISHED'
            elif availability_mode == 'draft':
                status = 'DRAFT'
            elif availability_mode == 'scheduled':
                status = 'PUBLISHED'
            else:
                flash("Select a valid quiz availability option.", 'danger')
                return render_template(
                    'assessment/create.html',
                    courses=teacher_courses,
                    default_type=assessment_type,
                    default_quiz_type=default_quiz_type
                )

        pdf_path = None
        if 'pdf_file' in request.files and request.files['pdf_file'].filename:
            try:
                subfolder = 'quizzes' if assessment_type == 'QUIZ' else 'assignments'
                pdf_path = save_upload(request.files['pdf_file'], subfolder=subfolder, custom_prefix=f"assessment_{course_id}")
            except ValueError as e:
                flash(str(e), 'danger')
                return render_template('assessment/create.html', courses=teacher_courses, default_type=assessment_type, default_quiz_type=default_quiz_type)

        assessment, err = AssessmentService.create_assessment(
            course_id=int(course_id),
            teacher_id=current_user.user_id,
            title=title,
            description=description,
            assessment_type=assessment_type,
            total_marks=float(total_marks),
            start_time=start_time,
            deadline=deadline,
            time_limit_minutes=int(time_limit) if time_limit and assessment_type == 'QUIZ' else None,
            allowed_attempts=int(allowed_attempts) if allowed_attempts else 1,
            negative_marking=float(negative_marking or 0),
            passing_marks=float(passing_marks) if passing_marks else None,
            max_warnings=int(max_warnings or 3),
            instructions=instructions,
            quiz_type=quiz_type if assessment_type == 'QUIZ' else None,
            allow_late_submissions=allow_late_submissions if assessment_type == 'ASSIGNMENT' else False,
            pdf_file_path=pdf_path,
            status=status
        )

        if err:
            flash(err, 'danger')
            return render_template('assessment/create.html', courses=teacher_courses, default_type=assessment_type, default_quiz_type=default_quiz_type)

        if assessment.is_quiz:
            question_texts = request.form.getlist('question_text')
            option_as = request.form.getlist('option_a')
            option_bs = request.form.getlist('option_b')
            option_cs = request.form.getlist('option_c')
            option_ds = request.form.getlist('option_d')
            correct_options = request.form.getlist('correct_option')
            question_marks = request.form.getlist('question_marks')
            question_types = request.form.getlist('question_type')
            question_count = len(question_texts)

            if question_count == 0:
                db.session.delete(assessment)
                db.session.commit()
                flash("Add at least one MCQ question before creating a quiz.", 'danger')
                return render_template(
                    'assessment/create.html',
                    courses=teacher_courses,
                    default_type=assessment_type, default_quiz_type=default_quiz_type
                )

            for index in range(question_count):
                values = [
                    question_texts[index] if index < len(question_texts) else '',
                    option_as[index] if index < len(option_as) else '',
                    option_bs[index] if index < len(option_bs) else '',
                    option_cs[index] if index < len(option_cs) else '',
                    option_ds[index] if index < len(option_ds) else '',
                    correct_options[index] if index < len(correct_options) else '',
                    question_marks[index] if index < len(question_marks) else '',
                ]
                question_type = (
                    question_types[index].upper()
                    if index < len(question_types) and question_types[index]
                    else ('WRITTEN' if quiz_type == 'QUESTION' else 'MCQ')
                )
                if not all(str(value).strip() for value in [values[0], values[6]]):
                    db.session.delete(assessment)
                    db.session.commit()
                    flash(f"Complete all fields for MCQ question {index + 1}.", 'danger')
                    return render_template(
                        'assessment/create.html',
                        courses=teacher_courses,
                        default_type=assessment_type, default_quiz_type=default_quiz_type
                    )
                try:
                    marks_value = float(values[6])
                except ValueError:
                    marks_value = 0
                if question_type not in {'WRITTEN', 'MCQ'}:
                    question_type = 'MCQ'
                if question_type == 'MCQ' and (
                    not all(str(value).strip() for value in values[1:5])
                    or values[5].upper() not in {'A', 'B', 'C', 'D'}
                ):
                    db.session.delete(assessment)
                    db.session.commit()
                    flash(f"MCQ question {index + 1} must include four options and a correct answer.", 'danger')
                    return render_template(
                        'assessment/create.html',
                        courses=teacher_courses,
                        default_type=assessment_type, default_quiz_type=default_quiz_type
                    )
                db.session.add(QuizQuestion(
                    assessment_id=assessment.assessment_id,
                    question_text=values[0].strip(),
                    question_type=question_type,
                    option_a=values[1].strip() or '-',
                    option_b=values[2].strip() or '-',
                    option_c=values[3].strip() or '-',
                    option_d=values[4].strip() or '-',
                    correct_option=values[5].upper() if question_type == 'MCQ' else '-',
                    marks=marks_value,
                    sort_order=index + 1,
                ))
            db.session.commit()

        flash(f"{assessment.assessment_type.capitalize()} '{assessment.title}' created successfully.", 'success')
        return redirect(url_for('teacher.assessments', type=assessment.assessment_type))

    return render_template('assessment/create.html', courses=teacher_courses, default_type=default_type, default_quiz_type=default_quiz_type)

@assessment_bp.route('/<int:assessment_id>')
@login_required
def detail(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if not verify_assessment_access(assessment, current_user):
        flash("You are not enrolled or authorized to view this assessment.", 'danger')
        abort(403)

    student_submission = None
    attempts_used = 0
    if current_user.is_student():
        submissions = Submission.query.filter_by(
            assessment_id=assessment.assessment_id,
            student_id=current_user.user_id
        ).order_by(Submission.attempt_number.desc()).all()
        attempts_used = len(submissions)
        student_submission = submissions[0] if submissions else None

    return render_template('assessment/detail.html',
                           assessment=assessment,
                           submission=student_submission,
                           attempts_used=attempts_used)

@assessment_bp.route('/<int:assessment_id>/publish', methods=['POST'])
@login_required
@teacher_required
def publish(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if assessment.teacher_id != current_user.user_id:
        abort(403)
    if assessment.status != 'DRAFT':
        flash("Only draft assessments can be published.", 'warning')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))
    if assessment.is_quiz and assessment.question_count == 0:
        flash("Add at least one question before publishing this quiz.", 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    assessment.status = 'PUBLISHED'
    if assessment.is_quiz:
        assessment.start_time = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.commit()
    flash(f"'{assessment.title}' is now published and available to students.", 'success')
    return redirect(url_for('teacher.assessments'))

@assessment_bp.route('/<int:assessment_id>/questions', methods=['POST'])
@login_required
@role_required('TEACHER', 'ADMIN')
def add_question(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if not current_user.is_admin() and assessment.teacher_id != current_user.user_id:
        abort(403)
    if not assessment.is_quiz:
        flash("Questions can only be added to quizzes.", 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))
    question_text = request.form.get('question_text', '').strip()
    options = {key: request.form.get(f'option_{key.lower()}', '').strip() for key in 'ABCD'}
    correct_option = request.form.get('correct_option', '').upper()
    try:
        marks = float(request.form.get('marks', '1'))
    except ValueError:
        marks = 0

    if not question_text or any(not value for value in options.values()):
        flash("Question text and all four options are required.", 'danger')
    elif correct_option not in options:
        flash("Select a valid correct option.", 'danger')
    elif marks <= 0:
        flash("Question marks must be greater than zero.", 'danger')
    else:
        question = QuizQuestion(
            assessment_id=assessment.assessment_id,
            question_text=question_text,
            option_a=options['A'],
            option_b=options['B'],
            option_c=options['C'],
            option_d=options['D'],
            correct_option=correct_option,
            marks=marks,
            sort_order=assessment.questions.count() + 1,
        )
        db.session.add(question)
        db.session.commit()
        flash("MCQ question added successfully.", 'success')
    return redirect(url_for('assessment.detail', assessment_id=assessment_id))

@assessment_bp.route('/questions/<int:question_id>/delete', methods=['POST'])
@login_required
@role_required('TEACHER', 'ADMIN')
def delete_question(question_id):
    question = QuizQuestion.query.get_or_404(question_id)
    if not current_user.is_admin() and question.assessment.teacher_id != current_user.user_id:
        abort(403)
    assessment_id = question.assessment_id
    db.session.delete(question)
    db.session.commit()
    flash("MCQ question deleted.", 'info')
    return redirect(url_for('assessment.detail', assessment_id=assessment_id))

@assessment_bp.route('/<int:assessment_id>/take')
@login_required
@student_required
def take(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if not verify_assessment_access(assessment, current_user):
        flash("You are not authorized to take this assessment.", 'danger')
        abort(403)

    if not assessment.is_quiz:
        flash("Only quizzes can be taken from the examination interface.", 'danger')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))
    if assessment.is_not_started():
        flash("This quiz has not started yet.", 'warning')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))
    if assessment.question_count == 0:
        flash("This quiz has no MCQ questions yet.", 'warning')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))
    if not assessment.is_open():
        flash("This quiz is not currently open.", 'warning')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    # Check attempt limit, excluding a resumable draft attempt.
    submissions = Submission.query.filter_by(
        assessment_id=assessment.assessment_id,
        student_id=current_user.user_id
    ).filter(Submission.status != 'IN_PROGRESS').all()

    if len(submissions) >= assessment.allowed_attempts:
        flash(f"You have already reached the maximum attempts ({assessment.allowed_attempts}) for this quiz.", 'warning')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    draft = Submission.query.filter_by(
        assessment_id=assessment.assessment_id,
        student_id=current_user.user_id,
        status='IN_PROGRESS'
    ).order_by(Submission.attempt_number.desc()).first()
    if draft is None:
        started_at = datetime.now(timezone.utc)
        draft = Submission(
            assessment_id=assessment.assessment_id,
            student_id=current_user.user_id,
            attempt_number=len(submissions) + 1,
            status='IN_PROGRESS',
            quiz_answers='{}',
            started_at=started_at,
        )
        db.session.add(draft)
        db.session.commit()

    questions = assessment.questions.all()
    return render_template('assessment/take_quiz.html',
                           assessment=assessment,
                           attempt_number=draft.attempt_number,
                           submission=draft,
                           questions=questions,
                           quiz_end_time=(
                               draft.started_at.replace(tzinfo=timezone.utc)
                               + timedelta(minutes=assessment.time_limit_minutes or 30)
                           ).timestamp() * 1000)

@assessment_bp.route('/<int:assessment_id>/download')
@login_required
def download_pdf(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if not verify_assessment_access(assessment, current_user):
        abort(403)

    if not assessment.pdf_file_path:
        flash("No instruction file has been uploaded for this assessment.", 'warning')
        return redirect(url_for('assessment.detail', assessment_id=assessment_id))

    upload_folder = current_app.config['UPLOAD_FOLDER']
    directory = os.path.dirname(os.path.join(upload_folder, assessment.pdf_file_path))
    filename = os.path.basename(assessment.pdf_file_path)

    # Log download activity for student
    if current_user.is_student():
        from services.activity_service import ActivityService
        ActivityService.log_event(
            student_id=current_user.user_id,
            assessment_id=assessment.assessment_id,
            event_type='DOWNLOAD',
            description=f"Downloaded assessment instruction file: {filename}",
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string
        )

    return send_from_directory(directory, filename, as_attachment=True)

@assessment_bp.route('/<int:assessment_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    if assessment.teacher_id != current_user.user_id and not current_user.is_admin():
        abort(403)

    if assessment.pdf_file_path:
        delete_upload(assessment.pdf_file_path)

    db.session.delete(assessment)
    db.session.commit()
    flash("Assessment deleted successfully.", 'info')
    return redirect(url_for('teacher.assessments'))
