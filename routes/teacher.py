import io
from datetime import datetime, timezone
from flask import Blueprint, render_template, request, flash, redirect, url_for, send_file
from flask_login import login_required, current_user
from models import db, Course, Assessment, Submission, Enrollment, Grade, ActivityLog, Warning, User, Department
from utils.decorators import teacher_required
from sqlalchemy import func, or_

teacher_bp = Blueprint('teacher', __name__, url_prefix='/teacher')

@teacher_bp.route('/dashboard')
@login_required
@teacher_required
def dashboard():
    teacher_courses = Course.query.filter_by(teacher_id=current_user.user_id).all()
    course_ids = [c.course_id for c in teacher_courses]

    total_courses = len(teacher_courses)
    
    total_students = Enrollment.query.filter(
        Enrollment.course_id.in_(course_ids),
        Enrollment.status == 'ACTIVE'
    ).distinct(Enrollment.student_id).count() if course_ids else 0

    active_assignments = Assessment.query.filter(
        Assessment.teacher_id == current_user.user_id,
        Assessment.assessment_type == 'ASSIGNMENT',
        Assessment.status.in_(['PUBLISHED', 'ACTIVE'])
    ).count()

    active_quizzes = Assessment.query.filter(
        Assessment.teacher_id == current_user.user_id,
        Assessment.assessment_type == 'QUIZ',
        Assessment.status.in_(['PUBLISHED', 'ACTIVE'])
    ).count()
    draft_assessments = Assessment.query.filter_by(
        teacher_id=current_user.user_id,
        status='DRAFT'
    ).count()
    completed_quizzes = Submission.query.join(Assessment).filter(
        Assessment.teacher_id == current_user.user_id,
        Assessment.assessment_type == 'QUIZ',
        Submission.status.in_(['SUBMITTED', 'AUTO_SUBMITTED', 'GRADED', 'TERMINATED'])
    ).count()

    # Submissions on teacher's assessments
    teacher_assessments = Assessment.query.filter_by(teacher_id=current_user.user_id).all()
    assessment_ids = [a.assessment_id for a in teacher_assessments]

    pending_submissions = Submission.query.filter(
        Submission.assessment_id.in_(assessment_ids),
        Submission.status.in_(['SUBMITTED', 'LATE', 'AUTO_SUBMITTED'])
    ).count() if assessment_ids else 0

    graded_submissions = Submission.query.filter(
        Submission.assessment_id.in_(assessment_ids),
        Submission.status == 'GRADED'
    ).count() if assessment_ids else 0
    terminated_attempts = Submission.query.filter(
        Submission.assessment_id.in_(assessment_ids),
        Submission.status == 'TERMINATED'
    ).count() if assessment_ids else 0
    graded_marks = [
        float(value[0]) for value in db.session.query(Submission.marks).filter(
            Submission.assessment_id.in_(assessment_ids),
            Submission.marks.isnot(None)
        ).all()
    ] if assessment_ids else []
    average_marks = round(sum(graded_marks) / len(graded_marks), 2) if graded_marks else 0

    # Recent submissions
    recent_submissions = Submission.query.filter(
        Submission.assessment_id.in_(assessment_ids)
    ).order_by(Submission.submitted_at.desc()).limit(6).all() if assessment_ids else []

    # Upcoming assessment deadlines
    now = datetime.now(timezone.utc)
    upcoming_deadlines = Assessment.query.filter(
        Assessment.teacher_id == current_user.user_id,
        Assessment.deadline >= now
    ).order_by(Assessment.deadline.asc()).limit(5).all()

    # Recent academic monitoring activity
    recent_activities = ActivityLog.query.filter(
        ActivityLog.assessment_id.in_(assessment_ids)
    ).order_by(ActivityLog.event_time.desc()).limit(6).all() if assessment_ids else []

    return render_template('teacher/dashboard.html',
                           total_courses=total_courses,
                           total_students=total_students,
                           active_assignments=active_assignments,
                           active_quizzes=active_quizzes,
                           draft_assessments=draft_assessments,
                           completed_quizzes=completed_quizzes,
                           pending_submissions=pending_submissions,
                           graded_submissions=graded_submissions,
                           terminated_attempts=terminated_attempts,
                           average_marks=average_marks,
                           recent_submissions=recent_submissions,
                           upcoming_deadlines=upcoming_deadlines,
                           recent_activities=recent_activities)

@teacher_bp.route('/courses')
@login_required
@teacher_required
def courses():
    teacher_courses = Course.query.filter_by(teacher_id=current_user.user_id).order_by(Course.course_code).all()
    return render_template('teacher/courses.html', courses=teacher_courses)

@teacher_bp.route('/courses/<int:course_id>/students')
@login_required
@teacher_required
def course_students(course_id):
    course = Course.query.get_or_404(course_id)
    if course.teacher_id != current_user.user_id and not current_user.is_admin():
        flash("You are not authorized to view students for this course.", 'danger')
        return redirect(url_for('teacher.courses'))

    enrollments = Enrollment.query.filter_by(course_id=course_id, status='ACTIVE').all()
    return render_template('teacher/course_students.html', course=course, enrollments=enrollments)

@teacher_bp.route('/search')
@login_required
@teacher_required
def search_students():
    term = request.args.get('q', '').strip()
    course_ids = [course.course_id for course in Course.query.filter_by(
        teacher_id=current_user.user_id,
        status='ACTIVE'
    ).all()]

    if course_ids:
        query = User.query.join(
            Enrollment, Enrollment.student_id == User.user_id
        ).filter(
            User.role == 'STUDENT',
            Enrollment.course_id.in_(course_ids),
            Enrollment.status == 'ACTIVE'
        ).distinct()
    else:
        query = User.query.filter_by(
            role='STUDENT',
            department_id=current_user.department_id
        )

    if term:
        pattern = f"%{term}%"
        query = query.outerjoin(
            Department, Department.department_id == User.department_id
        ).filter(or_(
            User.name.ilike(pattern),
            User.email.ilike(pattern),
            User.registration_number.ilike(pattern),
            Department.department_name.ilike(pattern)
        ))

    students = query.order_by(User.name).all()
    return render_template(
        'teacher/student_search.html',
        students=students,
        search_term=term
    )

@teacher_bp.route('/assessments')
@login_required
@teacher_required
def assessments():
    assessment_type = request.args.get('type')
    query = Assessment.query.filter_by(teacher_id=current_user.user_id)
    if assessment_type in ['ASSIGNMENT', 'QUIZ']:
        query = query.filter_by(assessment_type=assessment_type)
    assessments_list = query.order_by(Assessment.deadline.desc()).all()
    return render_template('teacher/assessments.html', assessments=assessments_list, current_type=assessment_type)

@teacher_bp.route('/submissions')
@login_required
@teacher_required
def submissions():
    teacher_assessments = Assessment.query.filter_by(teacher_id=current_user.user_id).all()
    assessment_ids = [a.assessment_id for a in teacher_assessments]

    assessment_id = request.args.get('assessment_id', type=int)
    status_filter = request.args.get('status')

    query = Submission.query.filter(Submission.assessment_id.in_(assessment_ids)) if assessment_ids else Submission.query.filter(Submission.submission_id == -1)
    
    if assessment_id:
        query = query.filter_by(assessment_id=assessment_id)
    if status_filter:
        query = query.filter_by(status=status_filter)

    submission_list = query.order_by(Submission.submitted_at.desc()).all()
    return render_template('teacher/submissions.html',
                           submissions=submission_list,
                           assessments=teacher_assessments,
                           current_assessment_id=assessment_id,
                           current_status=status_filter)

@teacher_bp.route('/activity-logs')
@login_required
@teacher_required
def activity_logs():
    teacher_assessments = Assessment.query.filter_by(teacher_id=current_user.user_id).all()
    assessment_ids = [a.assessment_id for a in teacher_assessments]

    assessment_id = request.args.get('assessment_id', type=int)
    event_type = request.args.get('event_type')

    query = ActivityLog.query.filter(ActivityLog.assessment_id.in_(assessment_ids)) if assessment_ids else ActivityLog.query.filter(ActivityLog.log_id == -1)

    if assessment_id:
        query = query.filter_by(assessment_id=assessment_id)
    if event_type:
        query = query.filter_by(event_type=event_type)

    logs = query.order_by(ActivityLog.event_time.desc()).limit(150).all()
    warnings = Warning.query.filter(Warning.assessment_id.in_(assessment_ids)).order_by(Warning.created_at.desc()).limit(100).all() if assessment_ids else []

    return render_template('teacher/activity_logs.html',
                           logs=logs,
                           warnings=warnings,
                           assessments=teacher_assessments,
                           current_assessment_id=assessment_id,
                           current_event_type=event_type)

def _report_context():
    courses = Course.query.filter_by(teacher_id=current_user.user_id).order_by(
        Course.semester, Course.course_code
    ).all()
    course_ids = [course.course_id for course in courses]
    course_id = request.args.get('course_id', type=int)
    student_id = request.args.get('student_id', type=int)
    assessment_id = request.args.get('assessment_id', type=int)
    department_id = request.args.get('department_id', type=int)
    semester = request.args.get('semester', '').strip()
    assessment_type = request.args.get('assessment_type')
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')

    selected_course = course_id if course_id in course_ids else None
    query = Assessment.query.filter(
        Assessment.teacher_id == current_user.user_id,
        Assessment.course_id.in_(course_ids or [-1])
    )
    if selected_course:
        query = query.filter_by(course_id=selected_course)
    if assessment_id:
        query = query.filter_by(assessment_id=assessment_id)
    if assessment_type in {'QUIZ', 'ASSIGNMENT'}:
        query = query.filter_by(assessment_type=assessment_type)
    if semester or department_id:
        query = query.join(Course)
        if semester:
            query = query.filter(Course.semester == semester)
        if department_id:
            query = query.filter(Course.department_id == department_id)
    if date_from:
        query = query.filter(Assessment.deadline >= datetime.fromisoformat(date_from))
    if date_to:
        query = query.filter(Assessment.start_time <= datetime.fromisoformat(date_to + 'T23:59:59'))
    assessments = query.order_by(Assessment.start_time, Assessment.assessment_id).all()

    departments = Department.query.order_by(Department.department_name).all()
    semesters = sorted({course.semester for course in courses})
    students_query = User.query.filter_by(role='STUDENT')
    if student_id:
        students_query = students_query.filter_by(user_id=student_id)
    if department_id:
        students_query = students_query.filter_by(department_id=department_id)
    students = students_query.order_by(User.name).all()
    return {
        'courses': courses,
        'assessments': assessments,
        'students': students,
        'departments': departments,
        'semesters': semesters,
        'course_id': selected_course,
        'student_id': student_id,
        'assessment_id': assessment_id,
        'department_id': department_id,
        'semester': semester,
        'assessment_type': assessment_type,
        'date_from': date_from,
        'date_to': date_to,
    }


@teacher_bp.route('/reports')
@login_required
@teacher_required
def reports():
    context = _report_context()
    assessment_stats = []
    for assess in context['assessments']:
        enrolled_count = Enrollment.query.filter_by(
            course_id=assess.course_id, status='ACTIVE'
        ).count()
        submissions = Submission.query.filter_by(assessment_id=assess.assessment_id).filter(
            Submission.status != 'IN_PROGRESS'
        ).all()
        marks = [float(item.marks) for item in submissions if item.marks is not None]
        assessment_stats.append({
            'assessment': assess,
            'enrolled': enrolled_count,
            'submitted': len(submissions),
            'pending': max(0, enrolled_count - len(submissions)),
            'late': sum(1 for item in submissions if item.is_late),
            'graded': sum(1 for item in submissions if item.status == 'GRADED'),
            'average': round(sum(marks) / len(marks), 2) if marks else 0,
            'highest': max(marks) if marks else 0,
            'lowest': min(marks) if marks else 0,
        })
    return render_template(
        'teacher/reports.html',
        **context,
        assessment_stats=assessment_stats,
        selected_course_id=context['course_id'],
        selected_student_id=context['student_id'],
        selected_assessment_id=context['assessment_id'],
        selected_department_id=context['department_id'],
        selected_semester=context['semester'],
        selected_assessment_type=context['assessment_type'],
        selected_date_from=context['date_from'],
        selected_date_to=context['date_to'],
    )


def _report_rows(context):
    now = datetime.now(timezone.utc)
    groups = {}
    summary = {
        'students': 0, 'average': 0, 'highest': 0, 'submitted': 0,
        'pending': 0, 'absent': 0, 'ungraded': 0, 'total_marks': 0,
        'obtained_marks': 0,
    }
    for assessment in context['assessments']:
        enrollments = Enrollment.query.filter_by(
            course_id=assessment.course_id, status='ACTIVE'
        ).all()
        course = assessment.course
        key = (course.semester, course.course_id)
        group = groups.setdefault(key, {'semester': course.semester, 'course': course, 'assessments': [], 'rows': {}})
        if assessment not in group['assessments']:
            group['assessments'].append(assessment)
        allowed_students = [
            enrollment.student for enrollment in enrollments
            if not context['student_id'] or enrollment.student_id == context['student_id']
        ]
        if context['department_id']:
            allowed_students = [
                student for student in allowed_students
                if student.department_id == context['department_id']
            ]
        for student in allowed_students:
            row = group['rows'].setdefault(student.user_id, {
                'student': student, 'cells': {}, 'obtained': 0.0,
                'possible': 0.0, 'submitted': 0, 'pending': 0,
                'absent': 0, 'ungraded': 0
            })
            submission = Submission.query.filter_by(
                assessment_id=assessment.assessment_id,
                student_id=student.user_id
            ).filter(Submission.status != 'IN_PROGRESS').order_by(
                Submission.attempt_number.desc()
            ).first()
            total = float(assessment.total_marks or 0)
            row['possible'] += total
            summary['total_marks'] += total
            if not submission:
                status = 'ABSENT' if assessment.deadline.replace(tzinfo=timezone.utc) < now else 'PENDING'
                row[status.lower()] += 1
                summary[status.lower()] += 1
                cell = f'{status} ({total:g})'
            elif submission.marks is None:
                row['ungraded'] += 1
                summary['ungraded'] += 1
                cell = f'UN GRADED / {total:g}'
            else:
                obtained = float(submission.marks)
                row['obtained'] += obtained
                summary['obtained_marks'] += obtained
                row['submitted'] += 1
                summary['submitted'] += 1
                cell = f'{obtained:g}/{total:g}'
            row['cells'][assessment.assessment_id] = cell
    for group in groups.values():
        group['assessments'].sort(key=lambda item: item.start_time)
        group['rows'] = sorted(group['rows'].values(), key=lambda row: row['student'].name.lower())
        for row in group['rows']:
            row['percentage'] = round((row['obtained'] / row['possible']) * 100, 2) if row['possible'] else 0
    all_rows = [row for group in groups.values() for row in group['rows']]
    summary['students'] = len(all_rows)
    percentages = [row['percentage'] for row in all_rows]
    summary['average'] = round(sum(percentages) / len(percentages), 2) if percentages else 0
    summary['highest'] = max(percentages) if percentages else 0
    return list(groups.values()), summary


@teacher_bp.route('/reports/pdf')
@login_required
@teacher_required
def reports_pdf():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A3, A4, landscape
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

    context = _report_context()
    groups, summary = _report_rows(context)
    mode = request.args.get('report_mode', 'class')
    buffer = io.BytesIO()
    page_size = landscape(A3 if any(len(group['assessments']) > 6 for group in groups) else A4)
    document = SimpleDocTemplate(
        buffer, pagesize=page_size, rightMargin=10 * mm, leftMargin=10 * mm,
        topMargin=12 * mm, bottomMargin=12 * mm
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=18, textColor=colors.HexColor('#17365d'), alignment=TA_CENTER, spaceAfter=4))
    styles.add(ParagraphStyle(name='ReportMeta', parent=styles['Normal'], fontSize=9, leading=12, alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='Cell', parent=styles['Normal'], fontName='Helvetica', fontSize=7, leading=8, textColor=colors.HexColor('#172b4d'), alignment=TA_LEFT))
    styles.add(ParagraphStyle(name='HeaderCell', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=8, textColor=colors.white, alignment=TA_CENTER))
    story = [
        Paragraph('UNIVERSITY OF ENGINEERING AND TECHNOLOGY, MARDAN', styles['ReportTitle']),
        Paragraph('QAMS · OFFICIAL ACADEMIC PERFORMANCE REPORT', styles['ReportMeta']),
        Spacer(1, 3),
        Paragraph(
            f'{mode.title()} Report · Generated {datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")}',
            styles['ReportMeta']
        ),
        Spacer(1, 6),
        Paragraph(
            f'Department: {next((d.department_name for d in context["departments"] if d.department_id == context["department_id"]), "All Departments")} · '
            f'Semester: {context["semester"] or "All Semesters"} · '
            f'Course: {next((c.course_code for c in context["courses"] if c.course_id == context["course_id"]), "All Courses")}',
            styles['ReportMeta']
        ),
        Spacer(1, 10),
    ]
    summary_data = [[
        'Students', 'Average %', 'Highest %', 'Submitted', 'Pending', 'Absent', 'Ungraded'
    ], [
        str(summary['students']), f'{summary["average"]:.2f}%', f'{summary["highest"]:.2f}%',
        str(summary['submitted']), str(summary['pending']), str(summary['absent']), str(summary['ungraded'])
    ]]
    summary_table = Table(summary_data, colWidths=[28 * mm] * 7)
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#17365d')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#eaf1f8')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.35, colors.HexColor('#9fbad0')),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 12))

    for index, group in enumerate(groups):
        assessments = group['assessments']
        story.append(Paragraph(
            f'{group["semester"]} · {group["course"].course_code} — {group["course"].course_name}',
            styles['Heading2']
        ))
        header = [
            Paragraph('Student', styles['HeaderCell']),
            Paragraph('Reg No.', styles['HeaderCell'])
        ] + [
            Paragraph(f'{item.assessment_type.title()}<br/>{item.title[:24]}<br/>(/{float(item.total_marks):g})', styles['HeaderCell'])
            for item in assessments
        ] + [
            Paragraph('Total', styles['HeaderCell']),
            Paragraph('%', styles['HeaderCell']),
            Paragraph('Status', styles['HeaderCell'])
        ]
        rows = [header]
        for row in group['rows']:
            status_parts = []
            if row['pending']: status_parts.append(f'Pending {row["pending"]}')
            if row['absent']: status_parts.append(f'Absent {row["absent"]}')
            if row['ungraded']: status_parts.append(f'Ungraded {row["ungraded"]}')
            status = ', '.join(status_parts) or 'Complete'
            rows.append([
                Paragraph(row['student'].name, styles['Cell']),
                Paragraph(row['student'].registration_number or '-', styles['Cell']),
                *[Paragraph(row['cells'].get(item.assessment_id, '-'), styles['Cell']) for item in assessments],
                f'{row["obtained"]:g}/{row["possible"]:g}',
                f'{row["percentage"]:.2f}%',
                Paragraph(status, styles['Cell']),
            ])
        if len(rows) == 1:
            rows.append([Paragraph('No enrolled students match the selected filters.', styles['Cell'])] + [''] * (len(header) - 1))
        widths = [30 * mm, 24 * mm] + [29 * mm] * len(assessments) + [25 * mm, 17 * mm, 30 * mm]
        table = Table(rows, repeatRows=1, colWidths=widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4e79')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#b7c9d6')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f6f9fc')]),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#172b4d')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(table)
        if index < len(groups) - 1:
            story.append(PageBreak())

    def draw_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.HexColor('#5b6b7a'))
        canvas.setStrokeColor(colors.HexColor('#dce5ef'))
        canvas.line(10 * mm, 11 * mm, page_size[0] - 10 * mm, 11 * mm)
        canvas.drawString(10 * mm, 7 * mm, 'QAMS · UET Mardan | Academic records')
        canvas.drawRightString(page_size[0] - 10 * mm, 7 * mm, f'Page {doc.page}')
        canvas.restoreState()

    document.build(story, onFirstPage=draw_page_number, onLaterPages=draw_page_number)
    buffer.seek(0)
    filename = 'qams_individual_academic_report.pdf' if mode == 'student' else 'qams_class_academic_report.pdf'
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype='application/pdf')
