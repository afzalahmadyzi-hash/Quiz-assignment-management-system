import pytest
from datetime import datetime, timezone, timedelta
from app import create_app
from config import TestConfig
from models import db, User, Department, Course, Assessment, Submission
from utils.security import verify_submission_ownership
from utils.file_handler import allowed_file

@pytest.fixture
def sec_data():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        dept = Department(department_name="Security", department_code="SEC")
        admin = User(name="Admin", email="admin@sec.edu", role="ADMIN")
        admin.set_password("pass123")
        teacher = User(name="Teacher", email="prof@sec.edu", role="TEACHER")
        teacher.set_password("pass123")
        student1 = User(name="Student 1", email="s1@sec.edu", role="STUDENT", registration_number="S1")
        student1.set_password("pass123")
        student2 = User(name="Student 2", email="s2@sec.edu", role="STUDENT", registration_number="S2")
        student2.set_password("pass123")

        db.session.add_all([dept, admin, teacher, student1, student2])
        db.session.commit()

        course = Course(course_code="SEC-101", course_name="Cybersecurity", department_id=dept.department_id, teacher_id=teacher.user_id, semester="Fall", academic_year="2026")
        db.session.add(course)
        db.session.commit()

        now = datetime.now(timezone.utc)
        assessment = Assessment(
            course_id=course.course_id,
            teacher_id=teacher.user_id,
            title="Crypto Lab",
            assessment_type="ASSIGNMENT",
            total_marks=20.0,
            start_time=now,
            deadline=now + timedelta(days=5)
        )
        db.session.add(assessment)
        db.session.commit()

        # Student 1 makes a submission
        sub1 = Submission(assessment_id=assessment.assessment_id, student_id=student1.user_id, attempt_number=1)
        db.session.add(sub1)
        db.session.commit()

        yield {
            'app': app,
            'admin': admin,
            'teacher': teacher,
            'student1': student1,
            'student2': student2,
            'sub1': sub1
        }

        db.session.remove()
        db.drop_all()

def test_idor_protection_submission_ownership(sec_data):
    """Verifies that Student 2 cannot access Student 1's submission (IDOR defense)."""
    sub = sec_data['sub1']
    assert verify_submission_ownership(sub, sec_data['student1']) is True
    assert verify_submission_ownership(sub, sec_data['student2']) is False
    assert verify_submission_ownership(sub, sec_data['teacher']) is True
    assert verify_submission_ownership(sub, sec_data['admin']) is True

def test_file_upload_whitelist():
    """Verify that only PDF and DOCX extensions are accepted."""
    assert allowed_file("assignment1.pdf") is True
    assert allowed_file("report.docx") is True
    assert allowed_file("document.PDF") is True
    assert allowed_file("payload.exe") is False
    assert allowed_file("malicious.php") is False
    assert allowed_file("shell.py") is False
    assert allowed_file("test.sh") is False

def test_role_access_restriction(sec_data):
    """Verify that students cannot access admin routes."""
    client = sec_data['app'].test_client()
    # Login as student
    client.post('/login', data={'email': 's1@sec.edu', 'password': 'pass123'})
    
    # Attempt to open admin dashboard
    res = client.get('/admin/dashboard')
    assert res.status_code == 403
