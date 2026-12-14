from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, User, Department, Course, Enrollment, Assessment, Submission
from utils.decorators import admin_required
from services.auth_service import AuthService
from sqlalchemy import func, or_

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_students = User.query.filter_by(role='STUDENT').count()
    total_teachers = User.query.filter_by(role='TEACHER').count()
    total_departments = Department.query.count()
    total_courses = Course.query.count()
    total_assessments = Assessment.query.count()
    total_submissions = Submission.query.count()
    active_users = User.query.filter_by(status='ACTIVE').count()
    inactive_users = User.query.filter_by(status='INACTIVE').count()

    total_assignments = Assessment.query.filter_by(assessment_type='ASSIGNMENT').count()
    total_quizzes = Assessment.query.filter_by(assessment_type='QUIZ').count()

    submitted_count = Submission.query.filter_by(status='SUBMITTED').count()
    late_count = Submission.query.filter_by(status='LATE').count()
    graded_count = Submission.query.filter_by(status='GRADED').count()
    auto_count = Submission.query.filter_by(status='AUTO_SUBMITTED').count()

    dept_stats = db.session.query(
        Department.department_name,
        func.count(User.user_id)
    ).join(User, Department.department_id == User.department_id) \
     .filter(User.role == 'STUDENT') \
     .group_by(Department.department_name).all()

    dept_labels = [d[0] for d in dept_stats]
    dept_data = [d[1] for d in dept_stats]

    recent_users = User.query.order_by(User.created_at.desc()).limit(6).all()
    recent_enrollments = Enrollment.query.order_by(
        Enrollment.enrollment_date.desc()
    ).limit(8).all()

    return render_template('admin/dashboard.html',
                           total_students=total_students,
                           total_teachers=total_teachers,
                           total_departments=total_departments,
                           total_courses=total_courses,
                           total_assessments=total_assessments,
                           total_submissions=total_submissions,
                           active_users=active_users,
                           inactive_users=inactive_users,
                           total_assignments=total_assignments,
                           total_quizzes=total_quizzes,
                           submitted_count=submitted_count,
                           late_count=late_count,
                           graded_count=graded_count,
                           auto_count=auto_count,
                           dept_labels=dept_labels,
                           dept_data=dept_data,
                           recent_users=recent_users,
                           recent_enrollments=recent_enrollments)

@admin_bp.route('/users', methods=['GET', 'POST'])
@login_required
@admin_required
def users():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'STUDENT')
        reg_number = request.form.get('registration_number', '').strip() or None
        dept_id = request.form.get('department_id')

        user, err = AuthService.create_user_by_admin(
            name=name,
            email=email,
            password=password,
            role=role,
            registration_number=reg_number,
            department_id=int(dept_id) if dept_id else None
        )
        if err:
            flash(err, 'danger')
        else:
            flash(f"User {user.name} ({user.role}) created successfully.", 'success')
            return redirect(url_for('admin.users'))

    role_filter = request.args.get('role')
    search_term = request.args.get('q', '').strip()
    query = User.query.outerjoin(Department, Department.department_id == User.department_id)

    if role_filter:
        query = query.filter(User.role == role_filter)
    if search_term:
        pattern = f"%{search_term}%"
        query = query.filter(
            or_(
                User.name.ilike(pattern),
                User.email.ilike(pattern),
                User.registration_number.ilike(pattern),
                Department.department_name.ilike(pattern)
            )
        )

    user_list = query.order_by(User.user_id.desc()).all()
    departments = Department.query.order_by(Department.department_name).all()
    return render_template('admin/users.html', users=user_list, departments=departments, current_role=role_filter, search_term=search_term)

@admin_bp.route('/users/<int:user_id>/edit', methods=['POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    role = request.form.get('role', '').strip().upper()
    registration_number = request.form.get('registration_number', '').strip().upper() or None
    department_id = request.form.get('department_id')

    if not name or not email or role not in {'ADMIN', 'TEACHER', 'STUDENT'}:
        flash("Name, email, and a valid role are required.", 'danger')
        return redirect(url_for('admin.users'))
    if User.query.filter(User.email == email, User.user_id != user.user_id).first():
        flash("Another user already uses this email address.", 'danger')
        return redirect(url_for('admin.users'))
    if registration_number and User.query.filter(
        User.registration_number == registration_number,
        User.user_id != user.user_id
    ).first():
        flash("Another user already uses this registration number.", 'danger')
        return redirect(url_for('admin.users'))

    user.name = name
    user.email = email
    user.role = role
    user.registration_number = registration_number
    user.department_id = int(department_id) if department_id else None
    db.session.commit()
    flash(f"User {user.name} updated successfully.", 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    if user.user_id == current_user.user_id:
        flash("You cannot deactivate your own administrative account.", 'warning')
        return redirect(url_for('admin.users'))

    user.status = 'INACTIVE' if user.status == 'ACTIVE' else 'ACTIVE'
    db.session.commit()
    flash(f"User {user.name} is now {user.status}.", 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.user_id == current_user.user_id:
        flash("You cannot delete your own account.", 'warning')
        return redirect(url_for('admin.users'))

    db.session.delete(user)
    db.session.commit()
    flash(f"User {user.name} was deleted successfully.", 'info')
    return redirect(url_for('admin.users'))

@admin_bp.route('/departments', methods=['GET', 'POST'])
@login_required
@admin_required
def departments():
    if request.method == 'POST':
        name = request.form.get('department_name', '').strip()
        code = request.form.get('department_code', '').strip().upper()

        if not name or not code:
            flash("Department name and code are required.", 'danger')
        elif Department.query.filter((Department.department_name == name) | (Department.department_code == code)).first():
            flash("A department with this name or code already exists.", 'danger')
        else:
            dept = Department(department_name=name, department_code=code)
            db.session.add(dept)
            db.session.commit()
            flash(f"Department {dept.department_name} ({dept.department_code}) created.", 'success')
            return redirect(url_for('admin.departments'))

    dept_list = Department.query.order_by(Department.department_name).all()
    return render_template('admin/departments.html', departments=dept_list)

@admin_bp.route('/departments/<int:department_id>/edit', methods=['POST'])
@login_required
@admin_required
def edit_department(department_id):
    dept = Department.query.get_or_404(department_id)
    name = request.form.get('department_name', '').strip()
    code = request.form.get('department_code', '').strip().upper()

    if not name or not code:
        flash("Department name and code are required.", 'danger')
        return redirect(url_for('admin.departments'))

    duplicate = Department.query.filter(
        Department.department_id != dept.department_id,
        (Department.department_name == name) | (Department.department_code == code)
    ).first()
    if duplicate:
        flash("A department with this name or code already exists.", 'danger')
        return redirect(url_for('admin.departments'))

    dept.department_name = name
    dept.department_code = code
    db.session.commit()
    flash(f"Department {dept.department_name} updated successfully.", 'success')
    return redirect(url_for('admin.departments'))

@admin_bp.route('/departments/<int:department_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_department(department_id):
    dept = Department.query.get_or_404(department_id)
    associated_users = User.query.filter_by(department_id=dept.department_id).count()
    associated_courses = Course.query.filter_by(department_id=dept.department_id).count()

    if associated_users or associated_courses:
        flash("Department cannot be deleted while it still has associated users, students, teachers, or courses. Reassign or remove those records first.", 'warning')
        return redirect(url_for('admin.departments'))

    db.session.delete(dept)
    db.session.commit()
    flash(f"Department {dept.department_name} was removed successfully.", 'info')
    return redirect(url_for('admin.departments'))

@admin_bp.route('/courses', methods=['GET', 'POST'])
@login_required
@admin_required
def courses():
    if request.method == 'POST':
        code = request.form.get('course_code', '').strip()
        name = request.form.get('course_name', '').strip()
        dept_id = request.form.get('department_id')
        teacher_id = request.form.get('teacher_id')
        semester = request.form.get('semester', 'Fall').strip()
        academic_year = request.form.get('academic_year', '2026').strip()

        if not code or not name or not dept_id:
            flash("Course code, name, and department are required.", 'danger')
        else:
            course = Course(
                course_code=code,
                course_name=name,
                department_id=int(dept_id),
                teacher_id=int(teacher_id) if teacher_id else None,
                semester=semester,
                academic_year=academic_year,
                status='ACTIVE'
            )
            db.session.add(course)
            db.session.commit()
            flash(f"Course {course.course_code} - {course.course_name} created successfully.", 'success')
            return redirect(url_for('admin.courses'))

    course_list = Course.query.order_by(Course.course_id.desc()).all()
    departments = Department.query.order_by(Department.department_name).all()
    teachers = User.query.filter_by(role='TEACHER', status='ACTIVE').order_by(User.name).all()
    return render_template('admin/courses.html', courses=course_list, departments=departments, teachers=teachers)

@admin_bp.route('/enrollments', methods=['GET', 'POST'])
@login_required
@admin_required
def enrollments():
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        course_id = request.form.get('course_id')

        if not student_id or not course_id:
            flash("Student and Course must be selected.", 'danger')
        else:
            existing = Enrollment.query.filter_by(student_id=int(student_id), course_id=int(course_id)).first()
            if existing:
                flash("This student is already enrolled in the selected course.", 'warning')
            else:
                enrollment = Enrollment(student_id=int(student_id), course_id=int(course_id), status='ACTIVE')
                db.session.add(enrollment)
                db.session.commit()
                flash("Student enrolled successfully.", 'success')
                return redirect(url_for('admin.enrollments'))

    search_term = request.args.get('q', '').strip()
    enrollment_query = Enrollment.query.join(User, Enrollment.student_id == User.user_id)
    if search_term:
        pattern = f"%{search_term}%"
        enrollment_query = enrollment_query.filter(or_(
            User.name.ilike(pattern),
            User.email.ilike(pattern),
            User.registration_number.ilike(pattern),
        ))
    enrollment_list = enrollment_query.order_by(Enrollment.enrollment_id.desc()).all()
    students = User.query.filter_by(role='STUDENT', status='ACTIVE').order_by(User.name).all()
    courses = Course.query.filter_by(status='ACTIVE').order_by(Course.course_name).all()
    return render_template('admin/enrollments.html', enrollments=enrollment_list, students=students, courses=courses, search_term=search_term)

@admin_bp.route('/enrollments/<int:enrollment_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    db.session.delete(enrollment)
    db.session.commit()
    flash("Enrollment removed successfully.", 'info')
    return redirect(url_for('admin.enrollments'))

@admin_bp.route('/search')
@login_required
@admin_required
def search():
    term = request.args.get('q', '').strip()
    students = AuthService.search_students(term)
    return render_template('admin/student_search.html', students=students, search_term=term)
