import json
from datetime import datetime, timezone
from models import db, Submission, Assessment

class SubmissionService:
    @staticmethod
    def submit_work(assessment_id, student_id, file_path=None, quiz_answers=None, is_auto_submit=False):
        """
        Processes and records a student submission:
        - Validates attempt count
        - Detects late submission against server deadline
        - Sets appropriate status (SUBMITTED, LATE, AUTO_SUBMITTED)
        """
        assessment = db.session.get(Assessment, assessment_id)
        if not assessment:
            return None, "Assessment not found."

        existing_submissions = Submission.query.filter_by(
            assessment_id=assessment_id,
            student_id=student_id
        ).filter(Submission.status != 'IN_PROGRESS').order_by(Submission.attempt_number.desc()).all()

        current_attempt = len(existing_submissions) + 1
        if current_attempt > assessment.allowed_attempts:
            return None, f"Maximum allowed attempts ({assessment.allowed_attempts}) reached."

        now = datetime.now(timezone.utc)
        if assessment.is_assignment:
            start = assessment.start_time
            if start.tzinfo is None:
                start = start.replace(tzinfo=timezone.utc)
            if now < start:
                return None, "This assignment is not available until its start date."

        deadline = assessment.deadline
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)

        is_late = now > deadline
        if assessment.is_assignment and is_late and not assessment.allow_late_submissions:
            return None, "The submission deadline has passed. Late submissions are not allowed for this assignment."

        if is_auto_submit:
            status = 'AUTO_SUBMITTED'
        elif is_late:
            status = 'LATE'
        else:
            status = 'SUBMITTED'

        submission = Submission.query.filter_by(
            assessment_id=assessment_id,
            student_id=student_id,
            attempt_number=current_attempt,
            status='IN_PROGRESS'
        ).first()
        if submission is None:
            submission = Submission(
                assessment_id=assessment_id,
                student_id=student_id,
                attempt_number=current_attempt,
            )
            db.session.add(submission)

        submission.file_path = file_path
        submission.quiz_answers = quiz_answers
        submission.submitted_at = now
        submission.is_late = is_late
        submission.status = status
        if assessment.is_quiz and quiz_answers:
            submission.marks = SubmissionService.calculate_quiz_marks(
                assessment, quiz_answers
            )
        db.session.commit()
        return submission, None

    @staticmethod
    def calculate_quiz_marks(assessment, answers_payload):
        try:
            answers = json.loads(answers_payload or '{}')
        except (TypeError, ValueError):
            answers = {}

        score = 0.0
        for question in assessment.questions.all():
            selected = str(answers.get(str(question.question_id), '')).upper()
            if question.question_type == 'WRITTEN':
                continue
            if selected == question.correct_option:
                score += float(question.marks)
            elif selected and float(assessment.negative_marking or 0) > 0:
                score -= float(assessment.negative_marking)
        return max(0.0, min(score, float(assessment.total_marks)))

    @staticmethod
    def terminate_quiz(submission, reason, warning_count=0):
        submission.status = 'TERMINATED'
        submission.marks = 0
        submission.warning_count = warning_count
        submission.termination_reason = reason
        submission.terminated_at = datetime.now(timezone.utc)
        submission.submitted_at = submission.submitted_at or datetime.now(timezone.utc)
        db.session.commit()
        return submission
