from datetime import datetime, timezone
from . import db

class Submission(db.Model):
    __tablename__ = 'submissions'

    submission_id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessments.assessment_id', ondelete='CASCADE'), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    file_path = db.Column(db.String(300), nullable=True)
    submitted_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    started_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    attempt_number = db.Column(db.Integer, nullable=False, default=1)
    marks = db.Column(db.Numeric(6, 2), nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='SUBMITTED') # IN_PROGRESS, SUBMITTED, LATE, GRADED, AUTO_SUBMITTED, TERMINATED, REJECTED
    is_late = db.Column(db.Boolean, nullable=False, default=False)
    quiz_answers = db.Column(db.Text, nullable=True)
    termination_reason = db.Column(db.Text, nullable=True)
    warning_count = db.Column(db.Integer, nullable=False, default=0)
    terminated_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        db.UniqueConstraint('assessment_id', 'student_id', 'attempt_number', name='uq_assessment_student_attempt'),
    )

    # Relationships
    assessment = db.relationship('Assessment', back_populates='submissions')
    student = db.relationship('User', back_populates='submissions')
    grade_record = db.relationship('Grade', back_populates='submission', uselist=False, cascade='all, delete-orphan')

    @property
    def is_graded(self):
        return self.status == 'GRADED' or self.marks is not None

    @property
    def is_locked(self):
        return self.status in {'TERMINATED', 'GRADED', 'SUBMITTED', 'LATE', 'AUTO_SUBMITTED'}

    def __repr__(self):
        return f"<Submission ID={self.submission_id} student={self.student_id} assessment={self.assessment_id}>"
