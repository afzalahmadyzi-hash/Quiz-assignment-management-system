from datetime import datetime, timezone
from models import db, ActivityLog, Warning

class ActivityService:
    @staticmethod
    def log_event(student_id, assessment_id, event_type, description=None, ip_address=None, user_agent=None):
        """Records an academic activity monitoring event in the database."""
        log = ActivityLog(
            student_id=student_id,
            assessment_id=assessment_id,
            event_type=event_type,
            event_description=description,
            event_time=datetime.now(timezone.utc),
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(log)
        db.session.commit()
        return log

    @staticmethod
    def record_warning(student_id, assessment_id, warning_type, warning_message):
        """
        Increments warning counter for a student on a specific assessment
        and stores the warning in the database.
        """
        existing_warnings = Warning.query.filter_by(
            student_id=student_id,
            assessment_id=assessment_id
        ).all()
        
        current_count = len(existing_warnings) + 1

        warning = Warning(
            student_id=student_id,
            assessment_id=assessment_id,
            warning_type=warning_type,
            warning_message=warning_message,
            warning_count=current_count,
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(warning)
        db.session.commit()
        return warning, current_count
