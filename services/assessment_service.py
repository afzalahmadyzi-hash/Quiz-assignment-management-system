from datetime import datetime, timezone
from models import db, Assessment, Course, Enrollment, Submission, User
from utils.validators import validate_time_window

class AssessmentService:
    @staticmethod
    def create_assessment(course_id, teacher_id, title, description, assessment_type,
                          total_marks, start_time, deadline, time_limit_minutes=None,
                          allowed_attempts=1, pdf_file_path=None, status='PUBLISHED',
                          negative_marking=0, passing_marks=None, max_warnings=3,
                          instructions=None, quiz_type=None, allow_late_submissions=False):
        """Creates a new assignment or quiz assessment."""
        if not title or not str(title).strip():
            return None, "Assessment title is required."

        if not course_id:
            return None, "Course is required."

        if not db.session.get(Course, course_id):
            return None, "Selected course does not exist."

        if not db.session.get(User, teacher_id):
            return None, "Teacher account does not exist."

        assessment_type = (assessment_type or 'ASSIGNMENT').upper()
        if assessment_type not in {'ASSIGNMENT', 'QUIZ'}:
            return None, "Assessment type must be ASSIGNMENT or QUIZ."
        quiz_type = (quiz_type or ('MCQ' if assessment_type == 'QUIZ' else None)).upper() if assessment_type == 'QUIZ' else None
        if assessment_type == 'QUIZ' and quiz_type not in {'QUESTION', 'MCQ', 'BOTH'}:
            return None, "Quiz type must be QUESTION, MCQ, or BOTH."

        try:
            total_marks_value = float(total_marks)
        except (TypeError, ValueError):
            return None, "Total marks must be a valid number."
        if total_marks_value <= 0:
            return None, "Total marks must be greater than zero."

        try:
            allowed_attempts_value = int(allowed_attempts)
        except (TypeError, ValueError):
            return None, "Allowed attempts must be a valid integer."
        if allowed_attempts_value <= 0:
            return None, "Allowed attempts must be at least 1."

        if assessment_type == 'QUIZ':
            try:
                time_limit_value = int(time_limit_minutes) if time_limit_minutes is not None else None
            except (TypeError, ValueError):
                return None, "Quiz time limit must be a valid integer."
            if time_limit_value is None or time_limit_value <= 0:
                return None, "Quiz time limit must be greater than zero."
        else:
            time_limit_value = None

        try:
            negative_marking_value = float(negative_marking or 0)
            max_warnings_value = int(max_warnings or 3)
            passing_marks_value = float(passing_marks) if passing_marks is not None else None
        except (TypeError, ValueError):
            return None, "Quiz scoring and warning settings must be valid numbers."
        if negative_marking_value < 0 or max_warnings_value < 0:
            return None, "Negative marking and warning limits cannot be negative."
        if passing_marks_value is not None and (
            passing_marks_value < 0 or passing_marks_value > total_marks_value
        ):
            return None, "Passing marks must be between zero and total marks."

        is_valid_time, time_msg = validate_time_window(start_time, deadline)
        if not is_valid_time:
            return None, time_msg

        assessment = Assessment(
            course_id=course_id,
            teacher_id=teacher_id,
            title=str(title).strip(),
            description=str(description).strip() if description else "",
            assessment_type=assessment_type,
            quiz_type=quiz_type,
            total_marks=total_marks_value,
            start_time=start_time,
            deadline=deadline,
            time_limit_minutes=time_limit_value,
            negative_marking=negative_marking_value,
            passing_marks=passing_marks_value,
            max_warnings=max_warnings_value,
            instructions=instructions,
            allow_late_submissions=bool(allow_late_submissions),
            allowed_attempts=allowed_attempts_value,
            pdf_file_path=pdf_file_path,
            status=status
        )
        db.session.add(assessment)
        db.session.commit()
        return assessment, None

    @staticmethod
    def update_assessment(assessment, title, description, total_marks, start_time,
                          deadline, time_limit_minutes=None, allowed_attempts=1,
                          pdf_file_path=None, status='PUBLISHED'):
        """Updates assessment configuration."""
        if not title or not str(title).strip():
            return None, "Assessment title is required."

        assessment_type = (assessment.assessment_type or 'ASSIGNMENT').upper()
        if assessment_type not in {'ASSIGNMENT', 'QUIZ'}:
            return None, "Assessment type must be ASSIGNMENT or QUIZ."

        try:
            total_marks_value = float(total_marks)
        except (TypeError, ValueError):
            return None, "Total marks must be a valid number."
        if total_marks_value <= 0:
            return None, "Total marks must be greater than zero."

        try:
            allowed_attempts_value = int(allowed_attempts)
        except (TypeError, ValueError):
            return None, "Allowed attempts must be a valid integer."
        if allowed_attempts_value <= 0:
            return None, "Allowed attempts must be at least 1."

        if assessment_type == 'QUIZ':
            try:
                time_limit_value = int(time_limit_minutes) if time_limit_minutes is not None else None
            except (TypeError, ValueError):
                return None, "Quiz time limit must be a valid integer."
            if time_limit_value is None or time_limit_value <= 0:
                return None, "Quiz time limit must be greater than zero."
        else:
            time_limit_value = None

        is_valid_time, time_msg = validate_time_window(start_time, deadline)
        if not is_valid_time:
            return None, time_msg

        assessment.title = str(title).strip()
        assessment.description = str(description).strip() if description else ""
        assessment.total_marks = total_marks_value
        assessment.start_time = start_time
        assessment.deadline = deadline
        assessment.time_limit_minutes = time_limit_value
        assessment.allowed_attempts = allowed_attempts_value
        assessment.status = status
        if pdf_file_path:
            assessment.pdf_file_path = pdf_file_path

        db.session.commit()
        return assessment, None

    @staticmethod
    def get_student_assessment_status(student_id, assessment_id):
        """Returns submission info and attempt count for a student."""
        submissions = Submission.query.filter_by(
            student_id=student_id,
            assessment_id=assessment_id
        ).order_by(Submission.attempt_number.desc()).all()

        attempt_count = len(submissions)
        latest_submission = submissions[0] if submissions else None
        return {
            'attempts_used': attempt_count,
            'latest_submission': latest_submission,
            'submissions': submissions
        }
