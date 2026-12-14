from datetime import datetime, timezone
from . import db

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'

    log_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessments.assessment_id', ondelete='CASCADE'), nullable=False, index=True)
    event_type = db.Column(db.String(50), nullable=False, index=True)
    event_description = db.Column(db.Text, nullable=True)
    event_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.Text, nullable=True)

    # Relationships
    student = db.relationship('User', back_populates='activity_logs')
    assessment = db.relationship('Assessment', back_populates='activity_logs')

    def __repr__(self):
        return f"<ActivityLog student={self.student_id} event={self.event_type} at={self.event_time}>"
