import pytest
from datetime import datetime, timezone, timedelta
from app import create_app
from config import TestConfig
from models import db, User, Department, Course, Assessment, Submission, Grade
from services.submission_service import SubmissionService
from services.grading_service import GradingService

@pytest.fixture
def setup_sub():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        dept = Department(department_name="IT", department_code="IT")
        teacher = User(name="Teacher", email="prof@it.edu", role="TEACHER")
        teacher.set_password("pass123")
        student = User(name="Student", email="stud@it.edu", role="STUDENT", registration_number="IT-01")
        student.set_password("pass123")
        db.session.add_all([dept, teacher, student])
        db.session.commit()

        course = Course(course_code="IT-200", course_name="Networks", department_id=dept.department_id, teacher_id=teacher.user_id, semester="Fall", academic_year="2026")
        db.session.add(course)
        db.session.commit()

        now = datetime.now(timezone.utc)
        assessment = Assessment(
            course_id=course.course_id,
            teacher_id=teacher.user_id,
            title="Subnetting Quiz",
            assessment_type="QUIZ",
            total_marks=20.0,
            start_time=now - timedelta(days=2),
            deadline=now + timedelta(days=2),
            allowed_attempts=1,
            status="PUBLISHED"
        )
        db.session.add(assessment)
        db.session.commit()

        yield {
            'student': student,
            'teacher': teacher,
            'assessment': assessment
        }

        db.session.remove()
        db.drop_all()

def test_submission_and_attempt_limit(setup_sub):
    # First attempt: success
    sub1, err1 = SubmissionService.submit_work(
        assessment_id=setup_sub['assessment'].assessment_id,
        student_id=setup_sub['student'].user_id,
        quiz_answers='{"q1": "255.255.255.0"}'
    )
    assert err1 is None
    assert sub1.status == "SUBMITTED"
    assert sub1.attempt_number == 1
    assert sub1.is_late is False

    # Second attempt: should be rejected
    sub2, err2 = SubmissionService.submit_work(
        assessment_id=setup_sub['assessment'].assessment_id,
        student_id=setup_sub['student'].user_id,
        quiz_answers='{"q1": "modified"}'
    )
    assert sub2 is None
    assert "Maximum allowed attempts" in err2

def test_grading_validation(setup_sub):
    sub, _ = SubmissionService.submit_work(
        assessment_id=setup_sub['assessment'].assessment_id,
        student_id=setup_sub['student'].user_id,
        quiz_answers='{"q1": "ok"}'
    )

    # Valid grading
    graded, err = GradingService.grade_submission(
        submission_id=sub.submission_id,
        teacher_id=setup_sub['teacher'].user_id,
        marks=18.5,
        feedback="Well calculated IP subnet."
    )
    assert err is None
    assert graded.status == "GRADED"
    assert graded.marks == 18.5

    # Invalid marks: exceeding total_marks (total is 20)
    _, err_exceed = GradingService.grade_submission(
        submission_id=sub.submission_id,
        teacher_id=setup_sub['teacher'].user_id,
        marks=25.0,
        feedback="Too high"
    )
    assert err_exceed is not None
    assert "cannot exceed assessment total marks" in err_exceed
