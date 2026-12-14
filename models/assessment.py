from datetime import datetime, timezone
from . import db

class Assessment(db.Model):
    __tablename__ = 'assessments'

    assessment_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.course_id', ondelete='CASCADE'), nullable=False, index=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    assessment_type = db.Column(db.String(20), nullable=False) # ASSIGNMENT, QUIZ
    quiz_type = db.Column(db.String(20), nullable=True) # QUESTION, MCQ, BOTH
    pdf_file_path = db.Column(db.String(300), nullable=True)
    total_marks = db.Column(db.Numeric(6, 2), nullable=False, default=100.00)
    start_time = db.Column(db.DateTime, nullable=False)
    deadline = db.Column(db.DateTime, nullable=False)
    time_limit_minutes = db.Column(db.Integer, nullable=True) # for Timed Quizzes
    negative_marking = db.Column(db.Numeric(6, 2), nullable=False, default=0.0)
    passing_marks = db.Column(db.Numeric(6, 2), nullable=True)
    max_warnings = db.Column(db.Integer, nullable=False, default=3)
    instructions = db.Column(db.Text, nullable=True)
    allow_late_submissions = db.Column(db.Boolean, nullable=False, default=False)
    allowed_attempts = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), nullable=False, default='PUBLISHED') # DRAFT, PUBLISHED, ACTIVE, CLOSED, ARCHIVED
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    course = db.relationship('Course', back_populates='assessments')
    teacher = db.relationship('User')
    submissions = db.relationship('Submission', back_populates='assessment', lazy='dynamic', cascade='all, delete-orphan')
    activity_logs = db.relationship('ActivityLog', back_populates='assessment', lazy='dynamic', cascade='all, delete-orphan')
    warnings = db.relationship('Warning', back_populates='assessment', lazy='dynamic', cascade='all, delete-orphan')
    questions = db.relationship(
        'QuizQuestion',
        back_populates='assessment',
        lazy='dynamic',
        cascade='all, delete-orphan',
        order_by='QuizQuestion.sort_order',
    )

    @property
    def question_count(self):
        return self.questions.count()

    @property
    def is_quiz(self):
        return self.assessment_type == 'QUIZ'

    @property
    def is_assignment(self):
        return self.assessment_type == 'ASSIGNMENT'

    @property
    def quiz_type_label(self):
        return {
            'QUESTION': 'Question-Based',
            'MCQ': 'MCQ',
            'BOTH': 'Combined',
        }.get(self.quiz_type, 'MCQ' if self.is_quiz else 'Assignment')

    def is_open(self):
        now = datetime.now(timezone.utc)
        # Ensure start_time / deadline timezone-aware comparison
        start = self.start_time if self.start_time.tzinfo else self.start_time.replace(tzinfo=timezone.utc)
        dead = self.deadline if self.deadline.tzinfo else self.deadline.replace(tzinfo=timezone.utc)
        return start <= now <= dead and self.status in ('PUBLISHED', 'ACTIVE')

    def is_available_to_students(self):
        if self.status not in ('PUBLISHED', 'ACTIVE'):
            return False
        if self.is_quiz:
            return self.is_open()
        now = datetime.now(timezone.utc)
        start = self.start_time if self.start_time.tzinfo else self.start_time.replace(tzinfo=timezone.utc)
        deadline = self.deadline if self.deadline.tzinfo else self.deadline.replace(tzinfo=timezone.utc)
        return start <= now <= deadline

    def assignment_status_for(self, submission=None):
        if not self.is_assignment:
            return None
        if submission:
            if submission.status == 'LATE' or submission.is_late:
                return 'Late'
            return 'Submitted'
        if self.is_not_started():
            return 'Upcoming'
        if self.is_past_deadline():
            return 'Missing'
        return 'Assigned'

    def is_past_deadline(self):
        now = datetime.now(timezone.utc)
        dead = self.deadline if self.deadline.tzinfo else self.deadline.replace(tzinfo=timezone.utc)
        return now > dead

    def is_not_started(self):
        now = datetime.now(timezone.utc)
        start = self.start_time if self.start_time.tzinfo else self.start_time.replace(tzinfo=timezone.utc)
        return now < start

    def __repr__(self):
        return f"<Assessment {self.assessment_type}: {self.title}>"
