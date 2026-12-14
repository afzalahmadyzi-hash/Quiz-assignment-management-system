from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .department import Department
from .user import User
from .course import Course
from .enrollment import Enrollment
from .assessment import Assessment
from .quiz_question import QuizQuestion
from .submission import Submission
from .grade import Grade
from .activity_log import ActivityLog
from .warning import Warning

__all__ = [
    'db',
    'Department',
    'User',
    'Course',
    'Enrollment',
    'Assessment',
    'QuizQuestion',
    'Submission',
    'Grade',
    'ActivityLog',
    'Warning'
]
