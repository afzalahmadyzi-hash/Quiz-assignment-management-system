from datetime import datetime, timezone
from . import db

class Department(db.Model):
    __tablename__ = 'departments'

    department_id = db.Column(db.Integer, primary_key=True)
    department_name = db.Column(db.String(150), unique=True, nullable=False)
    department_code = db.Column(db.String(20), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    users = db.relationship('User', back_populates='department', lazy='dynamic')
    courses = db.relationship('Course', back_populates='department', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Department {self.department_code}: {self.department_name}>"
