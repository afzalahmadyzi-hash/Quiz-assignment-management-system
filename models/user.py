from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from . import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='STUDENT', index=True) # ADMIN, TEACHER, STUDENT
    registration_number = db.Column(db.String(50), unique=True, nullable=True)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.department_id', ondelete='SET NULL'), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='ACTIVE') # ACTIVE, INACTIVE
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    department = db.relationship('Department', back_populates='users')
    courses_taught = db.relationship('Course', back_populates='teacher', lazy='dynamic')
    enrollments = db.relationship('Enrollment', back_populates='student', lazy='dynamic', cascade='all, delete-orphan')
    submissions = db.relationship('Submission', back_populates='student', lazy='dynamic', cascade='all, delete-orphan')
    activity_logs = db.relationship('ActivityLog', back_populates='student', lazy='dynamic', cascade='all, delete-orphan')
    warnings = db.relationship('Warning', back_populates='student', lazy='dynamic', cascade='all, delete-orphan')

    # Flask-Login integration
    def get_id(self):
        return str(self.user_id)

    @property
    def is_active(self):
        return self.status == 'ACTIVE'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == 'ADMIN'

    def is_teacher(self):
        return self.role == 'TEACHER'

    def is_student(self):
        return self.role == 'STUDENT'

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
