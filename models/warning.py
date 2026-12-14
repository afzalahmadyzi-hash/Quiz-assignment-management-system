from datetime import datetime, timezone
from . import db

class Warning(db.Model):
    __tablename__ = 'warnings'

    warning_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessments.assessment_id', ondelete='CASCADE'), nullable=False, index=True)
    warning_type = db.Column(db.String(50), nullable=False)
    warning_message = db.Column(db.Text, nullable=False)
    warning_count = db.Column(db.Integer, nullable=False, default=1)
    violation_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    student = db.relationship('User', back_populates='warnings')
    assessment = db.relationship('Assessment', back_populates='warnings')

    def __repr__(self):
        return f"<Warning #{self.warning_count} for student={self.student_id} type={self.warning_type}>"
