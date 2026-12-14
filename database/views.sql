-- =============================================================================
-- UNIVERSITY QUIZ & ASSIGNMENT MANAGEMENT SYSTEM (QAMS)
-- Database Views for Reporting, Analytics & Academic Monitoring
-- =============================================================================

-- Clean up existing views
DROP VIEW IF EXISTS vw_academic_activity_summary CASCADE;
DROP VIEW IF EXISTS vw_student_assessment_summary CASCADE;
DROP VIEW IF EXISTS vw_assignment_performance CASCADE;
DROP VIEW IF EXISTS vw_course_overview CASCADE;

-- -----------------------------------------------------------------------------
-- 1. COURSE OVERVIEW VIEW (Reporting 44.1)
-- Displays Course Code, Course Name, Teacher, Department, Total Students, Assignments & Quizzes
-- -----------------------------------------------------------------------------
CREATE VIEW vw_course_overview AS
SELECT 
    c.course_id,
    c.course_code,
    c.course_name,
    c.semester,
    c.academic_year,
    d.department_name,
    COALESCE(u.name, 'Unassigned') AS teacher_name,
    COUNT(DISTINCT e.student_id) AS total_enrolled_students,
    COUNT(DISTINCT CASE WHEN a.assessment_type = 'ASSIGNMENT' THEN a.assessment_id END) AS total_assignments,
    COUNT(DISTINCT CASE WHEN a.assessment_type = 'QUIZ' THEN a.assessment_id END) AS total_quizzes
FROM courses c
JOIN departments d ON c.department_id = d.department_id
LEFT JOIN users u ON c.teacher_id = u.user_id
LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.status = 'ACTIVE'
LEFT JOIN assessments a ON c.course_id = a.course_id
GROUP BY c.course_id, c.course_code, c.course_name, c.semester, c.academic_year, d.department_name, u.name;

-- -----------------------------------------------------------------------------
-- 2. ASSIGNMENT & QUIZ PERFORMANCE VIEW (Reporting 44.2)
-- Displays Total Students, Submitted, Pending, Late, Graded, Average, High, Low
-- -----------------------------------------------------------------------------
CREATE VIEW vw_assignment_performance AS
SELECT 
    a.assessment_id,
    a.title AS assessment_title,
    a.assessment_type,
    c.course_code,
    c.course_name,
    a.total_marks,
    a.deadline,
    COUNT(DISTINCT e.student_id) AS total_eligible_students,
    COUNT(DISTINCT s.submission_id) AS total_submissions,
    COUNT(DISTINCT CASE WHEN s.is_late = TRUE THEN s.submission_id END) AS late_submissions,
    COUNT(DISTINCT CASE WHEN s.status = 'GRADED' THEN s.submission_id END) AS graded_submissions,
    (COUNT(DISTINCT e.student_id) - COUNT(DISTINCT s.submission_id)) AS pending_submissions,
    ROUND(AVG(s.marks), 2) AS average_marks,
    MAX(s.marks) AS highest_marks,
    MIN(s.marks) AS lowest_marks
FROM assessments a
JOIN courses c ON a.course_id = c.course_id
LEFT JOIN enrollments e ON c.course_id = e.course_id AND e.status = 'ACTIVE'
LEFT JOIN submissions s ON a.assessment_id = s.assessment_id
GROUP BY a.assessment_id, a.title, a.assessment_type, c.course_code, c.course_name, a.total_marks, a.deadline;

-- -----------------------------------------------------------------------------
-- 3. STUDENT PERFORMANCE REPORT VIEW (Reporting 44.3)
-- Displays Student, Registration No, Total Assessments, Completed, Late, Avg Marks
-- -----------------------------------------------------------------------------
CREATE VIEW vw_student_assessment_summary AS
SELECT 
    u.user_id AS student_id,
    u.name AS student_name,
    u.registration_number,
    d.department_name,
    COUNT(DISTINCT a.assessment_id) AS total_assigned_assessments,
    COUNT(DISTINCT s.submission_id) AS completed_submissions,
    (COUNT(DISTINCT a.assessment_id) - COUNT(DISTINCT s.submission_id)) AS missing_submissions,
    COUNT(DISTINCT CASE WHEN s.is_late = TRUE THEN s.submission_id END) AS late_submissions,
    ROUND(AVG(s.marks), 2) AS average_marks
FROM users u
LEFT JOIN departments d ON u.department_id = d.department_id
JOIN enrollments e ON u.user_id = e.student_id AND e.status = 'ACTIVE'
JOIN assessments a ON e.course_id = a.course_id
LEFT JOIN submissions s ON a.assessment_id = s.assessment_id AND u.user_id = s.student_id
WHERE u.role = 'STUDENT'
GROUP BY u.user_id, u.name, u.registration_number, d.department_name;

-- -----------------------------------------------------------------------------
-- 4. ACADEMIC INTEGRITY & ACTIVITY REPORT VIEW (Reporting 44.4 & Section 35)
-- Displays Student, Assessment, Event Counts, Warnings
-- -----------------------------------------------------------------------------
CREATE VIEW vw_academic_activity_summary AS
SELECT 
    u.user_id AS student_id,
    u.name AS student_name,
    u.registration_number,
    a.assessment_id,
    a.title AS assessment_title,
    c.course_name,
    COUNT(al.log_id) AS total_activity_events,
    COUNT(CASE WHEN al.event_type = 'TAB_SWITCH' THEN 1 END) AS tab_switch_count,
    COUNT(CASE WHEN al.event_type IN ('WINDOW_BLUR', 'WINDOW_FOCUS') THEN 1 END) AS blur_focus_count,
    COUNT(CASE WHEN al.event_type IN ('COPY_ATTEMPT', 'PASTE_ATTEMPT', 'CUT_ATTEMPT') THEN 1 END) AS clipboard_attempt_count,
    COUNT(CASE WHEN al.event_type = 'FULLSCREEN_EXIT' THEN 1 END) AS fullscreen_exit_count,
    COALESCE(MAX(w.warning_count), 0) AS total_warnings_issued
FROM users u
JOIN activity_logs al ON u.user_id = al.student_id
JOIN assessments a ON al.assessment_id = a.assessment_id
JOIN courses c ON a.course_id = c.course_id
LEFT JOIN warnings w ON u.user_id = w.student_id AND a.assessment_id = w.assessment_id
GROUP BY u.user_id, u.name, u.registration_number, a.assessment_id, a.title, c.course_name;
