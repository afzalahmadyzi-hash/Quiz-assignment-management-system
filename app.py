import os
from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager, current_user
from config import Config
from models import db, User
from routes import register_routes
from sqlalchemy import inspect, text

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this university resource.'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def _ensure_development_demo_accounts(app):
    """Keeps demo credentials available for local and test deployments."""
    from models import Department

    if app.config.get('TESTING'):
        return

    department = Department.query.filter_by(department_code='CS').first()
    if department is None:
        department = Department(department_name='Computer Science', department_code='CS')
        db.session.add(department)
        db.session.flush()

    # Online (Vercel): never create or reset the public demo passwords.
    if os.environ.get('VERCEL'):
        password = os.environ.get('ADMIN_PASSWORD')
        if password and not User.query.filter_by(role='ADMIN').first():
            admin = User(name='System Administrator', email='admin@example.com',
                         role='ADMIN', registration_number='ADMIN-001',
                         department_id=department.department_id, status='ACTIVE')
            admin.set_password(password)
            db.session.add(admin)
        db.session.commit()
        return

    demo_accounts = (
        ('System Administrator', 'admin@example.com', 'ADMIN', 'ADMIN-001', 'admin123'),
        ('Dr. Sarah Johnson', 'teacher@example.com', 'TEACHER', 'TCH-001', 'teacher123'),
        ('Anees Student', 'student@example.com', 'STUDENT', 'CS-2023-001', 'student123'),
    )

    changed = False
    for name, email, role, registration_number, password in demo_accounts:
        user = User.query.filter_by(email=email).first()
        if user is None:
            user = User(
                name=name,
                email=email,
                role=role,
                registration_number=registration_number,
                department_id=department.department_id,
                status='ACTIVE'
            )
            db.session.add(user)
            changed = True
        else:
            user.name = name
            user.role = role
            user.registration_number = registration_number
            user.department_id = department.department_id
            user.status = 'ACTIVE'

        user.set_password(password)

    db.session.commit()
    if changed:
        print("Development demo accounts are ready.")

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()
        _migrate_enhancement_columns()
        _ensure_development_demo_accounts(app)

    # Ensure required upload directories exist
    upload_dirs = [
        os.path.join(app.config['UPLOAD_FOLDER'], 'assignments'),
        os.path.join(app.config['UPLOAD_FOLDER'], 'quizzes'),
        os.path.join(app.config['UPLOAD_FOLDER'], 'submissions'),
    ]
    for d in upload_dirs:
        os.makedirs(d, exist_ok=True)

    # Register blueprints
    register_routes(app)

    # Root route
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.is_admin():
                return redirect(url_for('admin.dashboard'))
            elif current_user.is_teacher():
                return redirect(url_for('teacher.dashboard'))
            else:
                return redirect(url_for('student.dashboard'))
        return redirect(url_for('auth.login'))

    # Context processors
    @app.context_processor
    def inject_global_data():
        return {
            'system_name': 'University Quiz & Assignment Management System (QAMS)',
            'current_year': 2026
        }

    # Custom HTTP error handlers
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    # CLI command: initialize database tables
    @app.cli.command("init-db")
    def init_db():
        """Creates all database tables defined in models."""
        db.create_all()
        print("Database tables initialized successfully.")

    # CLI command: seed database
    @app.cli.command("seed-db")
    def seed_db():
        """Seeds sample university data."""
        from services.auth_service import AuthService
        from models import Department, Course, Enrollment, Assessment, Submission, Grade, ActivityLog, Warning
        from datetime import datetime, timezone, timedelta

        # Check if already seeded
        if User.query.filter_by(email='admin@example.com').first():
            print("Database already contains seed data.")
            return

        print("Seeding database with university data...")
        # 1. Departments
        cs = Department(department_name='Computer Science', department_code='CS')
        se = Department(department_name='Software Engineering', department_code='SE')
        it = Department(department_name='Information Technology', department_code='IT')
        db.session.add_all([cs, se, it])
        db.session.commit()

        # 2. Users
        # Admin
        admin = User(name='System Administrator', email='admin@example.com', role='ADMIN', status='ACTIVE', department_id=cs.department_id)
        admin.set_password('admin123')
        
        # Teachers
        t1 = User(name='Dr. Sarah Johnson', email='teacher@example.com', role='TEACHER', registration_number='TCH-001', status='ACTIVE', department_id=cs.department_id)
        t1.set_password('teacher123')
        t2 = User(name='Prof. Alan Turing', email='alan.turing@university.edu', role='TEACHER', registration_number='TCH-002', status='ACTIVE', department_id=cs.department_id)
        t2.set_password('password123')
        t3 = User(name='Dr. Grace Hopper', email='grace.hopper@university.edu', role='TEACHER', registration_number='TCH-003', status='ACTIVE', department_id=se.department_id)
        t3.set_password('password123')
        t4 = User(name='Dr. John von Neumann', email='john.neumann@university.edu', role='TEACHER', registration_number='TCH-004', status='ACTIVE', department_id=se.department_id)
        t4.set_password('password123')
        t5 = User(name='Prof. Ada Lovelace', email='ada.lovelace@university.edu', role='TEACHER', registration_number='TCH-005', status='ACTIVE', department_id=it.department_id)
        t5.set_password('password123')

        # Demo Student
        s1 = User(name='Anees Student', email='student@example.com', role='STUDENT', registration_number='CS-2023-001', status='ACTIVE', department_id=cs.department_id)
        s1.set_password('student123')

        db.session.add_all([admin, t1, t2, t3, t4, t5, s1])

        # Additional 19 students
        other_students = []
        student_configs = [
            ('Bilal Ahmed', 'bilal.ahmed@student.edu', 'CS-2023-002', cs.department_id),
            ('Fatima Zahra', 'fatima.zahra@student.edu', 'CS-2023-003', cs.department_id),
            ('Hamza Tariq', 'hamza.tariq@student.edu', 'CS-2023-004', cs.department_id),
            ('Ayesha Khan', 'ayesha.khan@student.edu', 'CS-2023-005', cs.department_id),
            ('Zainab Ali', 'zainab.ali@student.edu', 'SE-2023-001', se.department_id),
            ('Usman Farooq', 'usman.farooq@student.edu', 'SE-2023-002', se.department_id),
            ('Maryam Bibi', 'maryam.bibi@student.edu', 'SE-2023-003', se.department_id),
            ('Omar Hassan', 'omar.hassan@student.edu', 'SE-2023-004', se.department_id),
            ('Hira Noor', 'hira.noor@student.edu', 'SE-2023-005', se.department_id),
            ('Ali Raza', 'ali.raza@student.edu', 'IT-2023-001', it.department_id),
            ('Sana Tariq', 'sana.tariq@student.edu', 'IT-2023-002', it.department_id),
            ('Saad Malik', 'saad.malik@student.edu', 'IT-2023-003', it.department_id),
            ('Maham Javed', 'maham.javed@student.edu', 'IT-2023-004', it.department_id),
            ('Danyal Sheikh', 'danyal.sheikh@student.edu', 'IT-2023-005', it.department_id),
            ('Zoya Siddiqui', 'zoya.siddiqui@student.edu', 'CS-2023-006', cs.department_id),
            ('Waleed Arshad', 'waleed.arshad@student.edu', 'CS-2023-007', cs.department_id),
            ('Natasha Shah', 'natasha.shah@student.edu', 'SE-2023-006', se.department_id),
            ('Talha Riaz', 'talha.riaz@student.edu', 'IT-2023-006', it.department_id),
            ('Iqra Rehman', 'iqra.rehman@student.edu', 'CS-2023-008', cs.department_id),
        ]
        for name, email, reg, dept_id in student_configs:
            st = User(name=name, email=email, role='STUDENT', registration_number=reg, status='ACTIVE', department_id=dept_id)
            st.set_password('password123')
            other_students.append(st)
            db.session.add(st)

        db.session.commit()

        # 3. Courses
        c1 = Course(course_code='CS-301', course_name='Database Systems', department_id=cs.department_id, teacher_id=t1.user_id, semester='Fall', academic_year='2026')
        c2 = Course(course_code='CS-201', course_name='Data Structures & Algorithms', department_id=cs.department_id, teacher_id=t2.user_id, semester='Fall', academic_year='2026')
        c3 = Course(course_code='SE-302', course_name='Software Architecture & Design', department_id=se.department_id, teacher_id=t3.user_id, semester='Fall', academic_year='2026')
        c4 = Course(course_code='SE-401', course_name='Software Quality Assurance', department_id=se.department_id, teacher_id=t4.user_id, semester='Fall', academic_year='2026')
        c5 = Course(course_code='IT-305', course_name='Web Technologies & Security', department_id=it.department_id, teacher_id=t5.user_id, semester='Fall', academic_year='2026')
        db.session.add_all([c1, c2, c3, c4, c5])
        db.session.commit()

        # 4. Enrollments
        all_students = [s1] + other_students
        for s in all_students[:10]:
            db.session.add(Enrollment(student_id=s.user_id, course_id=c1.course_id, status='ACTIVE'))
            db.session.add(Enrollment(student_id=s.user_id, course_id=c2.course_id, status='ACTIVE'))
        for s in all_students[5:15]:
            db.session.add(Enrollment(student_id=s.user_id, course_id=c3.course_id, status='ACTIVE'))
            db.session.add(Enrollment(student_id=s.user_id, course_id=c4.course_id, status='ACTIVE'))
        for s in all_students[10:]:
            db.session.add(Enrollment(student_id=s.user_id, course_id=c5.course_id, status='ACTIVE'))
        # Enroll demo student s1 in c5 as well
        db.session.add(Enrollment(student_id=s1.user_id, course_id=c5.course_id, status='ACTIVE'))
        db.session.commit()

        # 5. Assessments
        now = datetime.now(timezone.utc)
        a1 = Assessment(course_id=c1.course_id, teacher_id=t1.user_id, title='Database Lab Assignment 01: Relational Schema & 3NF Normalization',
                        description='Design a university database schema normalized to 3NF. Include relational diagrams and SQL constraints.',
                        assessment_type='ASSIGNMENT', pdf_file_path=None, total_marks=20.0,
                        start_time=now - timedelta(days=15), deadline=now + timedelta(days=10), allowed_attempts=1, status='PUBLISHED')
        a2 = Assessment(course_id=c1.course_id, teacher_id=t1.user_id, title='Database Fundamentals Quiz 01: SQL Queries and Joins',
                        description='Timed quiz testing SQL joins, group by, having clauses, and subqueries.',
                        assessment_type='QUIZ', pdf_file_path=None, total_marks=20.0,
                        start_time=now - timedelta(days=5), deadline=now + timedelta(days=12), time_limit_minutes=30, allowed_attempts=1, status='ACTIVE')
        a3 = Assessment(course_id=c1.course_id, teacher_id=t1.user_id, title='Database Assignment 02: Transaction Management & ACID Properties',
                        description='Analyze concurrency control, locks, and write transaction rollback scripts.',
                        assessment_type='ASSIGNMENT', pdf_file_path=None, total_marks=25.0,
                        start_time=now - timedelta(days=2), deadline=now + timedelta(days=18), allowed_attempts=2, status='PUBLISHED')
        a4 = Assessment(course_id=c2.course_id, teacher_id=t2.user_id, title='DSA Assignment 01: Balanced Binary Search Trees & AVL Rotations',
                        description='Implement AVL tree insertion and rebalancing algorithms with complexity analysis.',
                        assessment_type='ASSIGNMENT', pdf_file_path=None, total_marks=30.0,
                        start_time=now - timedelta(days=10), deadline=now + timedelta(days=5), allowed_attempts=1, status='PUBLISHED')
        a5 = Assessment(course_id=c2.course_id, teacher_id=t2.user_id, title='DSA Quiz 01: Graph Traversal & Shortest Path Algorithms',
                        description='Test on Dijkstra, Bellman-Ford, and asymptotic notations.',
                        assessment_type='QUIZ', pdf_file_path=None, total_marks=20.0,
                        start_time=now - timedelta(days=4), deadline=now + timedelta(days=8), time_limit_minutes=45, allowed_attempts=1, status='ACTIVE')
        a6 = Assessment(course_id=c3.course_id, teacher_id=t3.user_id, title='SE Architecture Assignment 01: Microservices Architecture Case Study',
                        description='Create a microservice architecture specification with API gateway and circuit breakers.',
                        assessment_type='ASSIGNMENT', pdf_file_path=None, total_marks=25.0,
                        start_time=now - timedelta(days=12), deadline=now + timedelta(days=14), allowed_attempts=1, status='PUBLISHED')
        a7 = Assessment(course_id=c3.course_id, teacher_id=t3.user_id, title='SE Design Quiz 01: SOLID Principles & Design Patterns',
                        description='Timed assessment covering Factory, Observer, and Singleton design patterns.',
                        assessment_type='QUIZ', pdf_file_path=None, total_marks=15.0,
                        start_time=now - timedelta(days=3), deadline=now + timedelta(days=9), time_limit_minutes=25, allowed_attempts=1, status='ACTIVE')
        a8 = Assessment(course_id=c4.course_id, teacher_id=t4.user_id, title='SQA Assignment 01: Test Automation Suite with Selenium & PyTest',
                        description='Develop automated regression tests for a web portal and submit test reports.',
                        assessment_type='ASSIGNMENT', pdf_file_path=None, total_marks=30.0,
                        start_time=now - timedelta(days=8), deadline=now + timedelta(days=15), allowed_attempts=1, status='PUBLISHED')
        a9 = Assessment(course_id=c4.course_id, teacher_id=t4.user_id, title='SQA Quiz 01: Black-box vs White-box Testing Techniques',
                        description='Equivalence partitioning, boundary value analysis, and code coverage.',
                        assessment_type='QUIZ', pdf_file_path=None, total_marks=20.0,
                        start_time=now - timedelta(days=6), deadline=now + timedelta(days=7), time_limit_minutes=30, allowed_attempts=1, status='ACTIVE')
        a10 = Assessment(course_id=c5.course_id, teacher_id=t5.user_id, title='Web Security Quiz 01: OWASP Top 10 & Web Defense',
                         description='Timed exam on XSS, CSRF, SQL Injection, and secure session management.',
                         assessment_type='QUIZ', pdf_file_path=None, total_marks=20.0,
                         start_time=now - timedelta(days=2), deadline=now + timedelta(days=20), time_limit_minutes=35, allowed_attempts=1, status='ACTIVE')

        db.session.add_all([a1, a2, a3, a4, a5, a6, a7, a8, a9, a10])
        db.session.commit()

        # 6. Submissions & Grades
        sub1 = Submission(assessment_id=a1.assessment_id, student_id=s1.user_id, submitted_at=now - timedelta(days=5),
                          attempt_number=1, marks=18.5, feedback='Excellent work on 3NF normalization. Diagram is very clear.',
                          status='GRADED', is_late=False)
        db.session.add(sub1)
        db.session.flush()
        db.session.add(Grade(submission_id=sub1.submission_id, teacher_id=t1.user_id, marks=18.5, feedback=sub1.feedback))

        sub2 = Submission(assessment_id=a2.assessment_id, student_id=s1.user_id, submitted_at=now - timedelta(days=3),
                          attempt_number=1, marks=19.0, feedback='Top score! Demonstrated mastery of SQL joins.',
                          status='GRADED', is_late=False, quiz_answers='{"q1": "B", "q2": "C", "q3": "A"}')
        db.session.add(sub2)
        db.session.flush()
        db.session.add(Grade(submission_id=sub2.submission_id, teacher_id=t1.user_id, marks=19.0, feedback=sub2.feedback))

        # Additional sample submissions from peers
        for idx, student in enumerate(other_students[:6]):
            s_marks = 15.0 + idx
            sub = Submission(assessment_id=a1.assessment_id, student_id=student.user_id, submitted_at=now - timedelta(days=4-idx),
                             attempt_number=1, marks=s_marks, feedback='Good effort and solid analysis.',
                             status='GRADED', is_late=False)
            db.session.add(sub)
            db.session.flush()
            db.session.add(Grade(submission_id=sub.submission_id, teacher_id=t1.user_id, marks=s_marks, feedback=sub.feedback))

        # 7. Activity Logs and Warnings
        db.session.add(ActivityLog(student_id=s1.user_id, assessment_id=a2.assessment_id, event_type='PAGE_OPENED',
                                   event_description='Assessment page loaded and quiz initiated.',
                                   event_time=now - timedelta(days=3, minutes=30), ip_address='127.0.0.1', user_agent='Mozilla/5.0'))
        db.session.add(ActivityLog(student_id=s1.user_id, assessment_id=a2.assessment_id, event_type='FULLSCREEN_ENTER',
                                   event_description='Student engaged fullscreen mode.',
                                   event_time=now - timedelta(days=3, minutes=29), ip_address='127.0.0.1', user_agent='Mozilla/5.0'))
        db.session.add(ActivityLog(student_id=s1.user_id, assessment_id=a2.assessment_id, event_type='TAB_SWITCH',
                                   event_description='Student switched browser tab (Visibility hidden).',
                                   event_time=now - timedelta(days=3, minutes=15), ip_address='127.0.0.1', user_agent='Mozilla/5.0'))
        db.session.add(Warning(student_id=s1.user_id, assessment_id=a2.assessment_id, warning_type='TAB_SWITCH',
                               warning_message='Warning 1: Please remain on the assessment page.',
                               warning_count=1, created_at=now - timedelta(days=3, minutes=15)))

        db.session.commit()
        print("Database seeded successfully with all sample records!")

    return app


def _migrate_enhancement_columns():
    """Apply additive schema changes for existing SQLite/PostgreSQL databases."""
    inspector = inspect(db.engine)
    column_additions = {
        'assessments': {
            'negative_marking': 'NUMERIC(6, 2) NOT NULL DEFAULT 0',
            'passing_marks': 'NUMERIC(6, 2)',
            'max_warnings': 'INTEGER NOT NULL DEFAULT 3',
            'instructions': 'TEXT',
            'quiz_type': "VARCHAR(20)",
            'allow_late_submissions': 'BOOLEAN NOT NULL DEFAULT FALSE',
        },
        'submissions': {
            'started_at': 'TIMESTAMP',
            'termination_reason': 'TEXT',
            'warning_count': 'INTEGER NOT NULL DEFAULT 0',
            'terminated_at': 'TIMESTAMP',
        },
        'warnings': {
            'violation_time': 'TIMESTAMP',
        },
        'quiz_questions': {
            'question_type': "VARCHAR(20) NOT NULL DEFAULT 'MCQ'",
        },
    }
    with db.engine.begin() as connection:
        for table_name, columns in column_additions.items():
            existing = {column['name'] for column in inspector.get_columns(table_name)}
            for column_name, definition in columns.items():
                if column_name not in existing:
                    connection.execute(text(
                        f'ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}'
                    ))

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
