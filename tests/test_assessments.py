import pytest
from datetime import datetime, timezone, timedelta
from app import create_app
from config import TestConfig
from models import db, User, Department, Course, Assessment
from services.assessment_service import AssessmentService

@pytest.fixture
def setup_data():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        dept = Department(department_name="Computer Science", department_code="CS")
        teacher = User(name="Teacher", email="prof@cs.edu", role="TEACHER")
        teacher.set_password("pass123")
        db.session.add_all([dept, teacher])
        db.session.commit()

        course = Course(
            course_code="CS-101",
            course_name="Intro to CS",
            department_id=dept.department_id,
            teacher_id=teacher.user_id,
            semester="Fall",
            academic_year="2026"
        )
        db.session.add(course)
        db.session.commit()

        yield {'course': course, 'teacher': teacher}

        db.session.remove()
        db.drop_all()

def test_create_assignment(setup_data):
    now = datetime.now(timezone.utc)
    assessment, err = AssessmentService.create_assessment(
        course_id=setup_data['course'].course_id,
        teacher_id=setup_data['teacher'].user_id,
        title="Python Basics Assignment",
        description="Write script solving 3 problems.",
        assessment_type="ASSIGNMENT",
        total_marks=50.0,
        start_time=now,
        deadline=now + timedelta(days=7),
        allowed_attempts=1
    )

    assert err is None
    assert assessment.assessment_id is not None
    assert assessment.is_assignment is True
    assert assessment.is_quiz is False

def test_invalid_deadline_rejected(setup_data):
    now = datetime.now(timezone.utc)
    # Deadline in the past before start_time
    assessment, err = AssessmentService.create_assessment(
        course_id=setup_data['course'].course_id,
        teacher_id=setup_data['teacher'].user_id,
        title="Invalid Dates Assignment",
        description="Should fail",
        assessment_type="ASSIGNMENT",
        total_marks=20.0,
        start_time=now,
        deadline=now - timedelta(days=1)
    )

    assert assessment is None
    assert "Deadline must be strictly after" in err
