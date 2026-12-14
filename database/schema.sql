-- =============================================================================
-- UNIVERSITY QUIZ & ASSIGNMENT MANAGEMENT SYSTEM (QAMS)
-- Database: PostgreSQL (3NF Normalized Relational Schema)
-- Description: Complete schema definition with constraints, foreign keys & indexes
-- =============================================================================

-- Clean up existing tables if reloading schema
DROP TABLE IF EXISTS warnings CASCADE;
DROP TABLE IF EXISTS activity_logs CASCADE;
DROP TABLE IF EXISTS grades CASCADE;
DROP TABLE IF EXISTS submissions CASCADE;
DROP TABLE IF EXISTS assessments CASCADE;
DROP TABLE IF EXISTS enrollments CASCADE;
DROP TABLE IF EXISTS courses CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS departments CASCADE;

-- -----------------------------------------------------------------------------
-- 1. DEPARTMENTS TABLE
-- -----------------------------------------------------------------------------
CREATE TABLE departments (
    department_id SERIAL PRIMARY KEY,
    department_name VARCHAR(150) NOT NULL UNIQUE,
    department_code VARCHAR(20) NOT NULL UNIQUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- 2. USERS TABLE
-- -----------------------------------------------------------------------------
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('ADMIN', 'TEACHER', 'STUDENT')),
    registration_number VARCHAR(50) UNIQUE,
    department_id INT REFERENCES departments(department_id) ON DELETE SET NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'INACTIVE')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- 3. COURSES TABLE
-- -----------------------------------------------------------------------------
CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    course_code VARCHAR(50) NOT NULL,
    course_name VARCHAR(150) NOT NULL,
    department_id INT NOT NULL REFERENCES departments(department_id) ON DELETE CASCADE,
    teacher_id INT REFERENCES users(user_id) ON DELETE SET NULL,
    semester VARCHAR(20) NOT NULL,
    academic_year VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'ARCHIVED')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (course_code, academic_year, semester)
);

-- -----------------------------------------------------------------------------
-- 4. ENROLLMENTS TABLE (Many-to-Many: Students <-> Courses)
-- -----------------------------------------------------------------------------
CREATE TABLE enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    enrollment_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'DROPPED', 'COMPLETED')),
    UNIQUE (student_id, course_id)
);

-- -----------------------------------------------------------------------------
-- 5. ASSESSMENTS TABLE (Assignments and Quizzes)
-- -----------------------------------------------------------------------------
CREATE TABLE assessments (
    assessment_id SERIAL PRIMARY KEY,
    course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    teacher_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    assessment_type VARCHAR(20) NOT NULL CHECK (assessment_type IN ('ASSIGNMENT', 'QUIZ')),
    quiz_type VARCHAR(20) CHECK (quiz_type IS NULL OR quiz_type IN ('QUESTION', 'MCQ', 'BOTH')),
    pdf_file_path VARCHAR(300),
    total_marks NUMERIC(6, 2) NOT NULL DEFAULT 100.00 CHECK (total_marks > 0),
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    deadline TIMESTAMP WITH TIME ZONE NOT NULL,
    time_limit_minutes INT DEFAULT NULL CHECK (time_limit_minutes IS NULL OR time_limit_minutes > 0),
    negative_marking NUMERIC(6, 2) NOT NULL DEFAULT 0 CHECK (negative_marking >= 0),
    passing_marks NUMERIC(6, 2) DEFAULT NULL CHECK (passing_marks IS NULL OR (passing_marks >= 0 AND passing_marks <= total_marks)),
    max_warnings INT NOT NULL DEFAULT 3 CHECK (max_warnings >= 0),
    instructions TEXT,
    allow_late_submissions BOOLEAN NOT NULL DEFAULT FALSE,
    allowed_attempts INT NOT NULL DEFAULT 1 CHECK (allowed_attempts >= 1),
    status VARCHAR(20) NOT NULL DEFAULT 'PUBLISHED' CHECK (status IN ('DRAFT', 'PUBLISHED', 'ACTIVE', 'CLOSED', 'ARCHIVED')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CHECK (deadline >= start_time)
);

-- -----------------------------------------------------------------------------
-- 6. SUBMISSIONS TABLE
-- -----------------------------------------------------------------------------
CREATE TABLE submissions (
    submission_id SERIAL PRIMARY KEY,
    assessment_id INT NOT NULL REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    student_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    file_path VARCHAR(300),
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    attempt_number INT NOT NULL DEFAULT 1 CHECK (attempt_number >= 1),
    marks NUMERIC(6, 2) DEFAULT NULL CHECK (marks IS NULL OR marks >= 0),
    feedback TEXT DEFAULT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'SUBMITTED' CHECK (status IN ('SUBMITTED', 'LATE', 'GRADED', 'AUTO_SUBMITTED', 'REJECTED')),
    is_late BOOLEAN NOT NULL DEFAULT FALSE,
    quiz_answers TEXT DEFAULT NULL, -- Stores student quiz response data / text if online
    termination_reason TEXT DEFAULT NULL,
    warning_count INT NOT NULL DEFAULT 0 CHECK (warning_count >= 0),
    terminated_at TIMESTAMP WITH TIME ZONE DEFAULT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (assessment_id, student_id, attempt_number)
);

-- -----------------------------------------------------------------------------
-- 7. GRADES TABLE
-- -----------------------------------------------------------------------------
CREATE TABLE grades (
    grade_id SERIAL PRIMARY KEY,
    submission_id INT NOT NULL UNIQUE REFERENCES submissions(submission_id) ON DELETE CASCADE,
    teacher_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    marks NUMERIC(6, 2) NOT NULL CHECK (marks >= 0),
    feedback TEXT,
    graded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- 8. ACTIVITY LOGS TABLE (Academic-Integrity Monitoring Events)
-- -----------------------------------------------------------------------------
CREATE TABLE activity_logs (
    log_id SERIAL PRIMARY KEY,
    student_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    assessment_id INT NOT NULL REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    event_type VARCHAR(50) NOT NULL CHECK (event_type IN (
        'PAGE_OPENED',
        'TAB_SWITCH',
        'WINDOW_BLUR',
        'WINDOW_FOCUS',
        'COPY_ATTEMPT',
        'PASTE_ATTEMPT',
        'CUT_ATTEMPT',
        'RIGHT_CLICK',
        'FULLSCREEN_ENTER',
        'FULLSCREEN_EXIT',
        'SHORTCUT_ATTEMPT',
        'SUBMISSION',
        'DOWNLOAD',
        'LOGIN',
        'LOGOUT'
    )),
    event_description TEXT,
    event_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45),
    user_agent TEXT
);

-- -----------------------------------------------------------------------------
-- 9. WARNINGS TABLE
-- -----------------------------------------------------------------------------
CREATE TABLE warnings (
    warning_id SERIAL PRIMARY KEY,
    student_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    assessment_id INT NOT NULL REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    warning_type VARCHAR(50) NOT NULL,
    warning_message TEXT NOT NULL,
    warning_count INT NOT NULL DEFAULT 1 CHECK (warning_count >= 1),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- 10. QUIZ QUESTIONS TABLE
-- -----------------------------------------------------------------------------
CREATE TABLE quiz_questions (
    question_id SERIAL PRIMARY KEY,
    assessment_id INT NOT NULL REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    question_text TEXT NOT NULL,
    question_type VARCHAR(20) NOT NULL DEFAULT 'MCQ' CHECK (question_type IN ('WRITTEN', 'MCQ')),
    option_a VARCHAR(500) NOT NULL,
    option_b VARCHAR(500) NOT NULL,
    option_c VARCHAR(500) NOT NULL,
    option_d VARCHAR(500) NOT NULL,
    correct_option CHAR(1) NOT NULL CHECK (correct_option IN ('A', 'B', 'C', 'D')),
    marks NUMERIC(6, 2) NOT NULL DEFAULT 1 CHECK (marks > 0),
    sort_order INT NOT NULL DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- 10. INDEXES FOR PERFORMANCE OPTIMIZATION
-- -----------------------------------------------------------------------------
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_dept ON users(department_id);
CREATE INDEX idx_courses_dept ON courses(department_id);
CREATE INDEX idx_courses_teacher ON courses(teacher_id);
CREATE INDEX idx_enrollments_student ON enrollments(student_id);
CREATE INDEX idx_enrollments_course ON enrollments(course_id);
CREATE INDEX idx_assessments_course ON assessments(course_id);
CREATE INDEX idx_assessments_teacher ON assessments(teacher_id);
CREATE INDEX idx_assessments_type ON assessments(assessment_type);
CREATE INDEX idx_submissions_assessment ON submissions(assessment_id);
CREATE INDEX idx_submissions_student ON submissions(student_id);
CREATE INDEX idx_activity_student_assessment ON activity_logs(student_id, assessment_id);
CREATE INDEX idx_activity_event_type ON activity_logs(event_type);
CREATE INDEX idx_warnings_student_assessment ON warnings(student_id, assessment_id);
CREATE INDEX idx_quiz_questions_assessment ON quiz_questions(assessment_id, sort_order);
