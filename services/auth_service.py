from sqlalchemy import or_
from models import db, User, Department
from utils.validators import is_valid_email, is_valid_password

class AuthService:
    @staticmethod
    def authenticate_user(email, password):
        """Validates credentials and returns active user if verified."""
        if not email or not password:
            return None, "Email and password are required."

        user = User.query.filter_by(email=email.strip().lower()).first()
        if not user or not user.check_password(password):
            return None, "Invalid email or password."

        if not user.is_active:
            return None, "Your account has been deactivated. Please contact an administrator."

        return user, None

    @staticmethod
    def register_student(name, email, password, registration_number, department_id):
        """Registers a new student account."""
        if not name or not email or not password or not registration_number:
            return None, "All fields are required."

        if not is_valid_email(email):
            return None, "Invalid email format."

        valid_pwd, pwd_msg = is_valid_password(password)
        if not valid_pwd:
            return None, pwd_msg

        clean_email = email.strip().lower()
        if User.query.filter_by(email=clean_email).first():
            return None, "An account with this email already exists."

        reg_number = registration_number.strip().upper()
        if User.query.filter_by(registration_number=reg_number).first():
            return None, "This registration number is already registered."

        department = db.session.get(Department, int(department_id)) if department_id else None
        if department_id and department is None:
            return None, "Selected department does not exist."

        user = User(
            name=name.strip(),
            email=clean_email,
            role='STUDENT',
            registration_number=reg_number,
            department_id=department.department_id if department else None,
            status='ACTIVE'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user, None

    @staticmethod
    def create_user_by_admin(name, email, password, role, registration_number=None, department_id=None):
        """Allows administrator to provision teachers, students, or admins."""
        if not name or not email or not password or not role:
            return None, "Name, email, password, and role are required."

        if not is_valid_email(email):
            return None, "Invalid email format."

        valid_pwd, pwd_msg = is_valid_password(password)
        if not valid_pwd:
            return None, pwd_msg

        clean_email = email.strip().lower()
        if User.query.filter_by(email=clean_email).first():
            return None, "A user with this email already exists."

        role_name = role.strip().upper()
        if role_name not in {'ADMIN', 'TEACHER', 'STUDENT'}:
            return None, "Role must be one of ADMIN, TEACHER, or STUDENT."

        if department_id is not None:
            try:
                dept_id = int(department_id)
            except (TypeError, ValueError):
                return None, "Invalid department selection."
            if not db.session.get(Department, dept_id):
                return None, "Selected department does not exist."
        else:
            dept_id = None

        reg_number = registration_number.strip().upper() if registration_number else None
        if reg_number and User.query.filter_by(registration_number=reg_number).first():
            return None, "Registration number already in use."

        user = User(
            name=name.strip(),
            email=clean_email,
            role=role_name,
            registration_number=reg_number,
            department_id=dept_id,
            status='ACTIVE'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user, None

    @staticmethod
    def search_students(search_term=None, department_id=None):
        """Search students globally by name, registration number, email, or department."""
        query = User.query.filter_by(role='STUDENT')
        if department_id:
            query = query.filter_by(department_id=int(department_id))

        term = (search_term or '').strip()
        if term:
            pattern = f"%{term}%"
            query = query.outerjoin(Department).filter(
                or_(
                    User.name.ilike(pattern),
                    User.email.ilike(pattern),
                    User.registration_number.ilike(pattern),
                    Department.department_name.ilike(pattern)
                )
            )

        return query.order_by(User.name).all()
