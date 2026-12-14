import pytest
from app import create_app
from config import TestConfig
from models import db, User, Department, Course, Enrollment

@pytest.fixture
def app_ctx():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        dept = Department(department_name="Software Engineering", department_code="SE")
        teacher = User(name="Teacher", email="teacher@test.edu", role="TEACHER")
        teacher.set_password("pass123")
        student = User(name="Student", email="student@test.edu", role="STUDENT", registration_number="SE-101")
        student.set_password("pass123")
        db.session.add_all([dept, teacher, student])
        db.session.commit()

        yield {
            'app': app,
            'dept': dept,
            'teacher': teacher,
            'student': student
        }

        db.session.remove()
        db.drop_all()

def test_course_creation(app_ctx):
    course = Course(
        course_code="SE-301",
        course_name="Software Design Patterns",
        department_id=app_ctx['dept'].department_id,
        teacher_id=app_ctx['teacher'].user_id,
        semester="Fall",
        academic_year="2026"
    )
    db.session.add(course)
    db.session.commit()

    saved = Course.query.filter_by(course_code="SE-301").first()
    assert saved is not None
    assert saved.course_name == "Software Design Patterns"
    assert saved.teacher.name == "Teacher"

def test_student_enrollment(app_ctx):
    course = Course(
        course_code="SE-202",
        course_name="Object-Oriented Programming",
        department_id=app_ctx['dept'].department_id,
        semester="Fall",
        academic_year="2026"
    )
    db.session.add(course)
    db.session.commit()

    enrollment = Enrollment(
        student_id=app_ctx['student'].user_id,
        course_id=course.course_id,
        status="ACTIVE"
    )
    db.session.add(enrollment)
    db.session.commit()

    assert course.enrolled_students_count == 1
    assert app_ctx['student'].enrollments.count() == 1
