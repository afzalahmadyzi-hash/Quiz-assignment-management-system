from datetime import datetime, timezone
from models import db, Submission, Grade
from utils.validators import validate_marks_range

class GradingService:
    @staticmethod
    def grade_submission(submission_id, teacher_id, marks, feedback):
        """Grades a student submission and writes to the grades table."""
        submission = db.session.get(Submission, submission_id)
        if not submission:
            return None, "Submission not found."

        total_marks = submission.assessment.total_marks
        is_valid_marks, msg = validate_marks_range(marks, total_marks)
        if not is_valid_marks:
            return None, msg

        submission.marks = marks
        submission.feedback = feedback.strip() if feedback else ""
        submission.status = 'GRADED'

        grade = Grade.query.filter_by(submission_id=submission_id).first()
        if grade:
            grade.teacher_id = teacher_id
            grade.marks = marks
            grade.feedback = feedback.strip() if feedback else ""
            grade.graded_at = datetime.now(timezone.utc)
        else:
            grade = Grade(
                submission_id=submission_id,
                teacher_id=teacher_id,
                marks=marks,
                feedback=feedback.strip() if feedback else "",
                graded_at=datetime.now(timezone.utc)
            )
            db.session.add(grade)

        db.session.commit()
        return submission, None
