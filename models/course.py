from datetime import datetime, timezone
from . import db

class Course(db.Model):
    __tablename__ = 'courses'

    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(50), nullable=False)
    course_name = db.Column(db.String(150), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.department_id', ondelete='CASCADE'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='SET NULL'), nullable=True)
    semester = db.Column(db.String(20), nullable=False)
    academic_year = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='ACTIVE') # ACTIVE, ARCHIVED
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        db.UniqueConstraint('course_code', 'academic_year', 'semester', name='uq_course_code_period'),
    )

    # Relationships
    department = db.relationship('Department', back_populates='courses')
    teacher = db.relationship('User', back_populates='courses_taught')
    enrollments = db.relationship('Enrollment', back_populates='course', lazy='dynamic', cascade='all, delete-orphan')
    assessments = db.relationship('Assessment', back_populates='course', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def enrolled_students_count(self):
        return self.enrollments.filter_by(status='ACTIVE').count()

    def __repr__(self):
        return f"<Course {self.course_code}: {self.course_name}>"
