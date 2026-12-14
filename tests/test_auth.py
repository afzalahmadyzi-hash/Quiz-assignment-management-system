import pytest
from app import create_app
from config import TestConfig
from models import db, User, Department

@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        # Create test department
        dept = Department(department_name="Computer Science", department_code="CS")
        db.session.add(dept)
        db.session.commit()

        # Create test users
        admin = User(name="Admin", email="admin@example.com", role="ADMIN", status="ACTIVE")
        admin.set_password("admin123")

        teacher = User(name="Teacher", email="teacher@example.com", role="TEACHER", status="ACTIVE", department_id=dept.department_id)
        teacher.set_password("teacher123")

        student = User(name="Student", email="student@example.com", role="STUDENT", registration_number="CS-001", status="ACTIVE", department_id=dept.department_id)
        student.set_password("student123")

        inactive = User(name="Inactive", email="inactive@example.com", role="STUDENT", status="INACTIVE")
        inactive.set_password("password123")

        db.session.add_all([admin, teacher, student, inactive])
        db.session.commit()

        with app.test_client() as test_client:
            yield test_client

        db.session.remove()
        db.drop_all()

def test_login_success(client):
    response = client.post('/login', data={'email': 'student@example.com', 'password': 'student123'}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Student Assessment Dashboard" in response.data

def test_login_invalid_password(client):
    response = client.post('/login', data={'email': 'student@example.com', 'password': 'wrongpassword'}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid email or password" in response.data

def test_login_inactive_user(client):
    response = client.post('/login', data={'email': 'inactive@example.com', 'password': 'password123'}, follow_redirects=True)
    assert response.status_code == 200
    assert b"deactivated" in response.data

def test_student_registration(client):
    response = client.post('/register', data={
        'name': 'New Student',
        'email': 'new.student@university.edu',
        'password': 'securepassword',
        'registration_number': 'CS-2024-999',
        'department_id': '1'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Registration successful" in response.data

def test_logout(client):
    client.post('/login', data={'email': 'student@example.com', 'password': 'student123'}, follow_redirects=True)
    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b"logged out" in response.data
