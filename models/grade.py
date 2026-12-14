from datetime import datetime, timezone
from . import db

class Grade(db.Model):
    __tablename__ = 'grades'

    grade_id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.submission_id', ondelete='CASCADE'), nullable=False, unique=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    marks = db.Column(db.Numeric(6, 2), nullable=False)
    feedback = db.Column(db.Text, nullable=True)
    graded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    submission = db.relationship('Submission', back_populates='grade_record')
    teacher = db.relationship('User')

    def __repr__(self):
        return f"<Grade ID={self.grade_id} marks={self.marks}>"
