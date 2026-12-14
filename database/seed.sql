-- =============================================================================
-- UNIVERSITY QUIZ & ASSIGNMENT MANAGEMENT SYSTEM (QAMS)
-- Realistic Sample Seed Data (PostgreSQL)
-- Contains: 3 Departments, 5 Teachers, 1 Admin, 20 Students, 5 Courses,
--           Enrollments, 10 Assessments, 25+ Submissions, Grades, Activity Logs, Warnings
-- =============================================================================

-- Clear existing data (in dependency order)
TRUNCATE TABLE warnings CASCADE;
TRUNCATE TABLE activity_logs CASCADE;
TRUNCATE TABLE grades CASCADE;
TRUNCATE TABLE submissions CASCADE;
TRUNCATE TABLE assessments CASCADE;
TRUNCATE TABLE enrollments CASCADE;
TRUNCATE TABLE courses CASCADE;
TRUNCATE TABLE users CASCADE;
TRUNCATE TABLE departments CASCADE;

-- -----------------------------------------------------------------------------
-- 1. DEPARTMENTS (3 Departments)
-- -----------------------------------------------------------------------------
INSERT INTO departments (department_id, department_name, department_code, created_at) VALUES
(1, 'Computer Science', 'CS', NOW()),
(2, 'Software Engineering', 'SE', NOW()),
(3, 'Information Technology', 'IT', NOW());

ALTER SEQUENCE departments_department_id_seq RESTART WITH 4;

-- -----------------------------------------------------------------------------
-- 2. USERS (1 Admin, 5 Teachers, 20 Students)
-- Password Hashes:
-- admin@example.com   -> admin123
-- teacher@example.com -> teacher123
-- student@example.com -> student123
-- All others          -> password123
-- -----------------------------------------------------------------------------

-- Administrator
INSERT INTO users (user_id, name, email, password_hash, role, registration_number, department_id, status) VALUES
(1, 'System Administrator', 'admin@example.com', 'scrypt:32768:8:1$qvmVgbbbQS0Or1h1$cf83f89fee76e17e1d25f5fa2ba23a84dec30c431ebb9faa2569f6088e4428204fea2ee23bf7fb862a08339e99638a032785d2523deee5336e11c06edc5963e9', 'ADMIN', NULL, 1, 'ACTIVE');

-- 5 Teachers
INSERT INTO users (user_id, name, email, password_hash, role, registration_number, department_id, status) VALUES
(2, 'Dr. Sarah Johnson', 'teacher@example.com', 'scrypt:32768:8:1$1Y5z8opnTWisFrpr$138f69bb771801c96d7dbe4af23f9bbbf3865d9a829dcdd3e86b0a8bac5f5c500b1cd07857f17a8f545813c35144ec26652c3441e2bfe42d0a8487afe5337090', 'TEACHER', 'TCH-001', 1, 'ACTIVE'),
(3, 'Prof. Alan Turing', 'alan.turing@university.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'TEACHER', 'TCH-002', 1, 'ACTIVE'),
(4, 'Dr. Grace Hopper', 'grace.hopper@university.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'TEACHER', 'TCH-003', 2, 'ACTIVE'),
(5, 'Dr. John von Neumann', 'john.neumann@university.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'TEACHER', 'TCH-004', 2, 'ACTIVE'),
(6, 'Prof. Ada Lovelace', 'ada.lovelace@university.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'TEACHER', 'TCH-005', 3, 'ACTIVE');

-- 20 Students
INSERT INTO users (user_id, name, email, password_hash, role, registration_number, department_id, status) VALUES
(7, 'Anees Student', 'student@example.com', 'scrypt:32768:8:1$4tllUZBNRNOZoIzk$9793f1f66b6da2638f484dcc15755b3cd5f9b3fe842c5b4fae4813ff627c96b997e067a8d96a0a6097a8bd897d9dca996fb0ce6f94b182d3806b461d86f3dddb', 'STUDENT', 'CS-2023-001', 1, 'ACTIVE'),
(8, 'Bilal Ahmed', 'bilal.ahmed@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'CS-2023-002', 1, 'ACTIVE'),
(9, 'Fatima Zahra', 'fatima.zahra@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'CS-2023-003', 1, 'ACTIVE'),
(10, 'Hamza Tariq', 'hamza.tariq@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'CS-2023-004', 1, 'ACTIVE'),
(11, 'Ayesha Khan', 'ayesha.khan@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'CS-2023-005', 1, 'ACTIVE'),
(12, 'Zainab Ali', 'zainab.ali@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'SE-2023-001', 2, 'ACTIVE'),
(13, 'Usman Farooq', 'usman.farooq@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'SE-2023-002', 2, 'ACTIVE'),
(14, 'Maryam Bibi', 'maryam.bibi@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'SE-2023-003', 2, 'ACTIVE'),
(15, 'Omar Hassan', 'omar.hassan@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'SE-2023-004', 2, 'ACTIVE'),
(16, 'Hira Noor', 'hira.noor@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'SE-2023-005', 2, 'ACTIVE'),
(17, 'Ali Raza', 'ali.raza@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'IT-2023-001', 3, 'ACTIVE'),
(18, 'Sana Tariq', 'sana.tariq@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'IT-2023-002', 3, 'ACTIVE'),
(19, 'Saad Malik', 'saad.malik@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'IT-2023-003', 3, 'ACTIVE'),
(20, 'Maham Javed', 'maham.javed@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'IT-2023-004', 3, 'ACTIVE'),
(21, 'Danyal Sheikh', 'danyal.sheikh@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'IT-2023-005', 3, 'ACTIVE'),
(22, 'Zoya Siddiqui', 'zoya.siddiqui@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'CS-2023-006', 1, 'ACTIVE'),
(23, 'Waleed Arshad', 'waleed.arshad@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'CS-2023-007', 1, 'ACTIVE'),
(24, 'Natasha Shah', 'natasha.shah@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'SE-2023-006', 2, 'ACTIVE'),
(25, 'Talha Riaz', 'talha.riaz@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'IT-2023-006', 3, 'ACTIVE'),
(26, 'Iqra Rehman', 'iqra.rehman@student.edu', 'scrypt:32768:8:1$d4pMU2wmA0Q190Q6$908b36d08de9869861b0676a9cfc8ba2e8cbcace712bd6736d27d2bd63dc8f935935e31743dd3e7c08a6abf8c34a6a74a9f65d14a563e2c71529af448b2c9645', 'STUDENT', 'CS-2023-008', 1, 'ACTIVE');

ALTER SEQUENCE users_user_id_seq RESTART WITH 27;

-- -----------------------------------------------------------------------------
-- 3. COURSES (5 Courses)
-- -----------------------------------------------------------------------------
INSERT INTO courses (course_id, course_code, course_name, department_id, teacher_id, semester, academic_year, status) VALUES
(1, 'CS-301', 'Database Systems', 1, 2, 'Fall', '2026', 'ACTIVE'),
(2, 'CS-201', 'Data Structures & Algorithms', 1, 3, 'Fall', '2026', 'ACTIVE'),
(3, 'SE-302', 'Software Architecture & Design', 2, 4, 'Fall', '2026', 'ACTIVE'),
(4, 'SE-401', 'Software Quality Assurance', 2, 5, 'Fall', '2026', 'ACTIVE'),
(5, 'IT-305', 'Web Technologies & Security', 3, 6, 'Fall', '2026', 'ACTIVE');

ALTER SEQUENCE courses_course_id_seq RESTART WITH 6;

-- -----------------------------------------------------------------------------
-- 4. ENROLLMENTS (Students enrolled across courses)
-- -----------------------------------------------------------------------------
INSERT INTO enrollments (enrollment_id, student_id, course_id, enrollment_date, status) VALUES
(1, 7, 1, NOW() - INTERVAL '30 days', 'ACTIVE'),
(2, 7, 2, NOW() - INTERVAL '30 days', 'ACTIVE'),
(3, 7, 5, NOW() - INTERVAL '30 days', 'ACTIVE'),
(4, 8, 1, NOW() - INTERVAL '30 days', 'ACTIVE'),
(5, 8, 2, NOW() - INTERVAL '30 days', 'ACTIVE'),
(6, 9, 1, NOW() - INTERVAL '30 days', 'ACTIVE'),
(7, 9, 2, NOW() - INTERVAL '30 days', 'ACTIVE'),
(8, 10, 1, NOW() - INTERVAL '30 days', 'ACTIVE'),
(9, 11, 1, NOW() - INTERVAL '30 days', 'ACTIVE'),
(10, 12, 3, NOW() - INTERVAL '30 days', 'ACTIVE'),
(11, 12, 4, NOW() - INTERVAL '30 days', 'ACTIVE'),
(12, 13, 3, NOW() - INTERVAL '30 days', 'ACTIVE'),
(13, 14, 3, NOW() - INTERVAL '30 days', 'ACTIVE'),
(14, 15, 4, NOW() - INTERVAL '30 days', 'ACTIVE'),
(15, 16, 4, NOW() - INTERVAL '30 days', 'ACTIVE'),
(16, 17, 5, NOW() - INTERVAL '30 days', 'ACTIVE'),
(17, 18, 5, NOW() - INTERVAL '30 days', 'ACTIVE'),
(18, 19, 5, NOW() - INTERVAL '30 days', 'ACTIVE'),
(19, 20, 5, NOW() - INTERVAL '30 days', 'ACTIVE'),
(20, 21, 5, NOW() - INTERVAL '30 days', 'ACTIVE'),
(21, 22, 1, NOW() - INTERVAL '30 days', 'ACTIVE'),
(22, 23, 1, NOW() - INTERVAL '30 days', 'ACTIVE'),
(23, 24, 3, NOW() - INTERVAL '30 days', 'ACTIVE'),
(24, 25, 5, NOW() - INTERVAL '30 days', 'ACTIVE'),
(25, 26, 2, NOW() - INTERVAL '30 days', 'ACTIVE');

ALTER SEQUENCE enrollments_enrollment_id_seq RESTART WITH 26;

-- -----------------------------------------------------------------------------
-- 5. ASSESSMENTS (10 Assessments: 5 Assignments & 5 Quizzes)
-- -----------------------------------------------------------------------------
INSERT INTO assessments (assessment_id, course_id, teacher_id, title, description, assessment_type, pdf_file_path, total_marks, start_time, deadline, time_limit_minutes, allowed_attempts, status) VALUES
-- Course 1: Database Systems (Teacher 2: Dr. Sarah Johnson)
(1, 1, 2, 'Database Lab Assignment 01: Relational Schema & 3NF Normalization', 'Design a university database schema normalized to 3NF. Include relational diagrams and SQL constraints.', 'ASSIGNMENT', 'assignments/database_lab_assignment_01.pdf', 20.00, NOW() - INTERVAL '15 days', NOW() + INTERVAL '10 days', NULL, 1, 'PUBLISHED'),
(2, 1, 2, 'Database Fundamentals Quiz 01: SQL Queries and Joins', 'Timed quiz testing SQL joins, group by, having clauses, and subqueries.', 'QUIZ', 'quizzes/database_fundamentals_quiz_01.pdf', 20.00, NOW() - INTERVAL '5 days', NOW() + INTERVAL '12 days', 30, 1, 'ACTIVE'),
(3, 1, 2, 'Database Assignment 02: Transaction Management & ACID Properties', 'Analyze concurrency control, locks, and write transaction rollback scripts.', 'ASSIGNMENT', 'assignments/database_assignment_02.pdf', 25.00, NOW() - INTERVAL '2 days', NOW() + INTERVAL '18 days', NULL, 2, 'PUBLISHED'),

-- Course 2: Data Structures & Algorithms (Teacher 3: Prof. Alan Turing)
(4, 2, 3, 'DSA Assignment 01: Balanced Binary Search Trees & AVL Rotations', 'Implement AVL tree insertion and rebalancing algorithms with complexity analysis.', 'ASSIGNMENT', 'assignments/dsa_assignment_01.pdf', 30.00, NOW() - INTERVAL '10 days', NOW() + INTERVAL '5 days', NULL, 1, 'PUBLISHED'),
(5, 2, 3, 'DSA Quiz 01: Graph Traversal & Shortest Path Algorithms', 'Test on Dijkstra, Bellman-Ford, and asymptotic notations.', 'QUIZ', 'quizzes/dsa_quiz_01.pdf', 20.00, NOW() - INTERVAL '4 days', NOW() + INTERVAL '8 days', 45, 1, 'ACTIVE'),

-- Course 3: Software Architecture & Design (Teacher 4: Dr. Grace Hopper)
(6, 3, 4, 'SE Architecture Assignment 01: Microservices Architecture Case Study', 'Create a microservice architecture specification with API gateway and circuit breakers.', 'ASSIGNMENT', 'assignments/se_architecture_01.pdf', 25.00, NOW() - INTERVAL '12 days', NOW() + INTERVAL '14 days', NULL, 1, 'PUBLISHED'),
(7, 3, 4, 'SE Design Quiz 01: SOLID Principles & Design Patterns', 'Timed assessment covering Factory, Observer, and Singleton design patterns.', 'QUIZ', 'quizzes/se_design_quiz_01.pdf', 15.00, NOW() - INTERVAL '3 days', NOW() + INTERVAL '9 days', 25, 1, 'ACTIVE'),

-- Course 4: Software Quality Assurance (Teacher 5: Dr. John von Neumann)
(8, 4, 5, 'SQA Assignment 01: Test Automation Suite with Selenium & PyTest', 'Develop automated regression tests for a web portal and submit test reports.', 'ASSIGNMENT', 'assignments/sqa_assignment_01.pdf', 30.00, NOW() - INTERVAL '8 days', NOW() + INTERVAL '15 days', NULL, 1, 'PUBLISHED'),
(9, 4, 5, 'SQA Quiz 01: Black-box vs White-box Testing Techniques', 'Equivalence partitioning, boundary value analysis, and code coverage.', 'QUIZ', 'quizzes/sqa_quiz_01.pdf', 20.00, NOW() - INTERVAL '6 days', NOW() + INTERVAL '7 days', 30, 1, 'ACTIVE'),

-- Course 5: Web Technologies & Security (Teacher 6: Prof. Ada Lovelace)
(10, 5, 6, 'Web Security Quiz 01: OWASP Top 10 & Web Defense', 'Timed exam on XSS, CSRF, SQL Injection, and secure session management.', 'QUIZ', 'quizzes/web_security_quiz_01.pdf', 20.00, NOW() - INTERVAL '2 days', NOW() + INTERVAL '20 days', 35, 1, 'ACTIVE');

ALTER SEQUENCE assessments_assessment_id_seq RESTART WITH 11;

-- -----------------------------------------------------------------------------
-- 6. SUBMISSIONS (25+ Submissions representing various statuses)
-- -----------------------------------------------------------------------------
INSERT INTO submissions (submission_id, assessment_id, student_id, file_path, submitted_at, attempt_number, marks, feedback, status, is_late, quiz_answers) VALUES
-- Assessment 1: Database Lab Assignment 01 (CS-301)
(1, 1, 7, 'submissions/CS-2023-001_Database_Assignment01.pdf', NOW() - INTERVAL '5 days', 1, 18.50, 'Excellent work on 3NF normalization. Diagram is very clear.', 'GRADED', FALSE, NULL),
(2, 1, 8, 'submissions/CS-2023-002_Database_Assignment01.pdf', NOW() - INTERVAL '4 days', 1, 16.00, 'Good schema, but consider indexing foreign keys.', 'GRADED', FALSE, NULL),
(3, 1, 9, 'submissions/CS-2023-003_Database_Assignment01.pdf', NOW() - INTERVAL '3 days', 1, 19.00, 'Comprehensive work and well-documented constraints.', 'GRADED', FALSE, NULL),
(4, 1, 10, 'submissions/CS-2023-004_Database_Assignment01.pdf', NOW() - INTERVAL '2 days', 1, 14.50, 'Normalization needs more explanation for transitive dependencies.', 'GRADED', FALSE, NULL),
(5, 1, 11, 'submissions/CS-2023-005_Database_Assignment01.pdf', NOW() - INTERVAL '1 days', 1, NULL, NULL, 'SUBMITTED', FALSE, NULL),
(6, 1, 22, 'submissions/CS-2023-006_Database_Assignment01.pdf', NOW() - INTERVAL '6 hours', 1, NULL, NULL, 'SUBMITTED', FALSE, NULL),

-- Assessment 2: Database Fundamentals Quiz 01 (CS-301) - Timed
(7, 2, 7, NULL, NOW() - INTERVAL '3 days', 1, 19.00, 'Top score! Demonstrated mastery of SQL joins.', 'GRADED', FALSE, '{"q1": "B", "q2": "C", "q3": "A", "q4": "D", "q5": "INNER JOIN"}'),
(8, 2, 8, NULL, NOW() - INTERVAL '2 days', 1, 17.00, 'Strong performance. Minor slip on subquery syntax.', 'GRADED', FALSE, '{"q1": "B", "q2": "C", "q3": "B", "q4": "D", "q5": "LEFT JOIN"}'),
(9, 2, 9, NULL, NOW() - INTERVAL '2 days', 1, 15.50, 'Satisfactory result.', 'GRADED', FALSE, '{"q1": "A", "q2": "C", "q3": "A", "q4": "D", "q5": "INNER JOIN"}'),
(10, 2, 10, NULL, NOW() - INTERVAL '1 days', 1, NULL, NULL, 'AUTO_SUBMITTED', FALSE, '{"q1": "B", "q2": "C", "q3": "A"}'),
(11, 2, 11, NULL, NOW() - INTERVAL '12 hours', 1, NULL, NULL, 'SUBMITTED', FALSE, '{"q1": "B", "q2": "C", "q3": "A", "q4": "D", "q5": "INNER JOIN"}'),

-- Assessment 4: DSA Assignment 01 (CS-201)
(12, 4, 7, 'submissions/CS-2023-001_DSA_Assignment01.pdf', NOW() - INTERVAL '6 days', 1, 28.00, 'Flawless AVL rotation logic and clean code comments.', 'GRADED', FALSE, NULL),
(13, 4, 8, 'submissions/CS-2023-002_DSA_Assignment01.pdf', NOW() - INTERVAL '5 days', 1, 25.50, 'Well documented.', 'GRADED', FALSE, NULL),
(14, 4, 9, 'submissions/CS-2023-003_DSA_Assignment01.pdf', NOW() - INTERVAL '4 days', 1, NULL, NULL, 'SUBMITTED', FALSE, NULL),
(15, 4, 26, 'submissions/CS-2023-008_DSA_Assignment01.pdf', NOW() - INTERVAL '2 hours', 1, NULL, NULL, 'LATE', TRUE, NULL),

-- Assessment 5: DSA Quiz 01 (CS-201)
(16, 5, 7, NULL, NOW() - INTERVAL '2 days', 1, 18.00, 'Great graph traversal understanding.', 'GRADED', FALSE, '{"q1": "O(V+E)", "q2": "Dijkstra"}'),
(17, 5, 8, NULL, NOW() - INTERVAL '1 days', 1, NULL, NULL, 'SUBMITTED', FALSE, '{"q1": "O(V+E)", "q2": "Bellman-Ford"}'),

-- Assessment 6: SE Architecture Assignment 01 (SE-302)
(18, 6, 12, 'submissions/SE-2023-001_Architecture_Assignment.pdf', NOW() - INTERVAL '7 days', 1, 23.50, 'Well thought out API Gateway design.', 'GRADED', FALSE, NULL),
(19, 6, 13, 'submissions/SE-2023-002_Architecture_Assignment.pdf', NOW() - INTERVAL '6 days', 1, 21.00, 'Good circuit breaker explanation.', 'GRADED', FALSE, NULL),
(20, 6, 14, 'submissions/SE-2023-003_Architecture_Assignment.pdf', NOW() - INTERVAL '3 days', 1, NULL, NULL, 'SUBMITTED', FALSE, NULL),
(21, 6, 24, 'submissions/SE-2023-006_Architecture_Assignment.pdf', NOW() - INTERVAL '1 days', 1, NULL, NULL, 'LATE', TRUE, NULL),

-- Assessment 7: SE Design Quiz 01 (SE-302)
(22, 7, 12, NULL, NOW() - INTERVAL '2 days', 1, 14.00, 'Good grasp of SOLID principles.', 'GRADED', FALSE, '{"q1": "Single Responsibility"}'),
(23, 7, 13, NULL, NOW() - INTERVAL '1 days', 1, NULL, NULL, 'AUTO_SUBMITTED', FALSE, '{"q1": "Open Closed"}'),

-- Assessment 8: SQA Assignment 01 (SE-401)
(24, 8, 15, 'submissions/SE-2023-004_SQA_Assignment01.docx', NOW() - INTERVAL '4 days', 1, 27.00, 'Very robust PyTest fixtures and report output.', 'GRADED', FALSE, NULL),
(25, 8, 16, 'submissions/SE-2023-005_SQA_Assignment01.docx', NOW() - INTERVAL '2 days', 1, NULL, NULL, 'SUBMITTED', FALSE, NULL),

-- Assessment 10: Web Security Quiz 01 (IT-305)
(26, 10, 7, NULL, NOW() - INTERVAL '1 days', 1, 19.50, 'Excellent security awareness regarding CSRF and XSS.', 'GRADED', FALSE, '{"q1": "CSRF Token", "q2": "Parameterized Query"}'),
(27, 10, 17, NULL, NOW() - INTERVAL '1 days', 1, 16.00, 'Good understanding of SQLi prevention.', 'GRADED', FALSE, '{"q1": "SameSite Cookie"}'),
(28, 10, 18, NULL, NOW() - INTERVAL '5 hours', 1, NULL, NULL, 'SUBMITTED', FALSE, '{"q1": "CSP Headers"}');

ALTER SEQUENCE submissions_submission_id_seq RESTART WITH 29;

-- -----------------------------------------------------------------------------
-- 7. GRADES (Corresponding records for graded submissions)
-- -----------------------------------------------------------------------------
INSERT INTO grades (grade_id, submission_id, teacher_id, marks, feedback, graded_at) VALUES
(1, 1, 2, 18.50, 'Excellent work on 3NF normalization. Diagram is very clear.', NOW() - INTERVAL '4 days'),
(2, 2, 2, 16.00, 'Good schema, but consider indexing foreign keys.', NOW() - INTERVAL '3 days'),
(3, 3, 2, 19.00, 'Comprehensive work and well-documented constraints.', NOW() - INTERVAL '2 days'),
(4, 4, 2, 14.50, 'Normalization needs more explanation for transitive dependencies.', NOW() - INTERVAL '1 days'),
(5, 7, 2, 19.00, 'Top score! Demonstrated mastery of SQL joins.', NOW() - INTERVAL '2 days'),
(6, 8, 2, 17.00, 'Strong performance. Minor slip on subquery syntax.', NOW() - INTERVAL '1 days'),
(7, 9, 2, 15.50, 'Satisfactory result.', NOW() - INTERVAL '1 days'),
(8, 12, 3, 28.00, 'Flawless AVL rotation logic and clean code comments.', NOW() - INTERVAL '5 days'),
(9, 13, 3, 25.50, 'Well documented.', NOW() - INTERVAL '4 days'),
(10, 16, 3, 18.00, 'Great graph traversal understanding.', NOW() - INTERVAL '1 days'),
(11, 18, 4, 23.50, 'Well thought out API Gateway design.', NOW() - INTERVAL '6 days'),
(12, 19, 4, 21.00, 'Good circuit breaker explanation.', NOW() - INTERVAL '5 days'),
(13, 22, 4, 14.00, 'Good grasp of SOLID principles.', NOW() - INTERVAL '1 days'),
(14, 24, 5, 27.00, 'Very robust PyTest fixtures and report output.', NOW() - INTERVAL '3 days'),
(15, 26, 6, 19.50, 'Excellent security awareness regarding CSRF and XSS.', NOW() - INTERVAL '12 hours'),
(16, 27, 6, 16.00, 'Good understanding of SQLi prevention.', NOW() - INTERVAL '8 hours');

ALTER SEQUENCE grades_grade_id_seq RESTART WITH 17;

-- -----------------------------------------------------------------------------
-- 8. ACTIVITY LOGS (Realistic academic activity during assessments)
-- -----------------------------------------------------------------------------
INSERT INTO activity_logs (log_id, student_id, assessment_id, event_type, event_description, event_time, ip_address, user_agent) VALUES
(1, 7, 2, 'PAGE_OPENED', 'Assessment page loaded and instructions viewed.', NOW() - INTERVAL '3 days 35 minutes', '192.168.1.101', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),
(2, 7, 2, 'FULLSCREEN_ENTER', 'Student entered fullscreen assessment mode.', NOW() - INTERVAL '3 days 34 minutes', '192.168.1.101', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),
(3, 7, 2, 'TAB_SWITCH', 'Student switched browser tab (Visibility hidden).', NOW() - INTERVAL '3 days 20 minutes', '192.168.1.101', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),
(4, 7, 2, 'WINDOW_FOCUS', 'Student returned to assessment page.', NOW() - INTERVAL '3 days 19 minutes', '192.168.1.101', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),
(5, 7, 2, 'SUBMISSION', 'Quiz completed and submitted successfully.', NOW() - INTERVAL '3 days 5 minutes', '192.168.1.101', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),

(6, 8, 2, 'PAGE_OPENED', 'Assessment page loaded.', NOW() - INTERVAL '2 days 40 minutes', '192.168.1.102', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),
(7, 8, 2, 'COPY_ATTEMPT', 'Student attempted clipboard copy (Ctrl+C).', NOW() - INTERVAL '2 days 32 minutes', '192.168.1.102', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),
(8, 8, 2, 'RIGHT_CLICK', 'Context menu access attempted.', NOW() - INTERVAL '2 days 25 minutes', '192.168.1.102', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),
(9, 8, 2, 'SUBMISSION', 'Quiz submitted.', NOW() - INTERVAL '2 days 10 minutes', '192.168.1.102', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0'),

(10, 10, 2, 'PAGE_OPENED', 'Quiz started.', NOW() - INTERVAL '1 days 30 minutes', '192.168.1.105', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/124.0'),
(11, 10, 2, 'TAB_SWITCH', 'Student switched browser tab.', NOW() - INTERVAL '1 days 22 minutes', '192.168.1.105', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/124.0'),
(12, 10, 2, 'TAB_SWITCH', 'Student left page second time.', NOW() - INTERVAL '1 days 15 minutes', '192.168.1.105', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/124.0'),
(13, 10, 2, 'FULLSCREEN_EXIT', 'Fullscreen exited before completion.', NOW() - INTERVAL '1 days 8 minutes', '192.168.1.105', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/124.0'),
(14, 10, 2, 'SUBMISSION', 'Timer expired: auto-submitted.', NOW() - INTERVAL '1 days', '192.168.1.105', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/124.0'),

(15, 12, 7, 'PAGE_OPENED', 'SE Design Quiz opened.', NOW() - INTERVAL '2 days 25 minutes', '192.168.1.112', 'Mozilla/5.0 (Macintosh; Intel Mac OS X) Chrome/122.0'),
(16, 12, 7, 'FULLSCREEN_ENTER', 'Fullscreen mode engaged.', NOW() - INTERVAL '2 days 24 minutes', '192.168.1.112', 'Mozilla/5.0 (Macintosh; Intel Mac OS X) Chrome/122.0'),
(17, 12, 7, 'SUBMISSION', 'Quiz submitted smoothly with zero integrity alerts.', NOW() - INTERVAL '2 days 5 minutes', '192.168.1.112', 'Mozilla/5.0 (Macintosh; Intel Mac OS X) Chrome/122.0');

ALTER SEQUENCE activity_logs_log_id_seq RESTART WITH 18;

-- -----------------------------------------------------------------------------
-- 9. WARNINGS (Stored warnings displayed to students)
-- -----------------------------------------------------------------------------
INSERT INTO warnings (warning_id, student_id, assessment_id, warning_type, warning_message, warning_count, created_at) VALUES
(1, 7, 2, 'TAB_SWITCH', 'Warning 1: Please remain on the assessment page.', 1, NOW() - INTERVAL '3 days 20 minutes'),
(2, 8, 2, 'COPY_ATTEMPT', 'Warning: Copying and pasting is not permitted during assessment.', 1, NOW() - INTERVAL '2 days 32 minutes'),
(3, 8, 2, 'RIGHT_CLICK', 'Notice: Context menu right-click is disabled.', 2, NOW() - INTERVAL '2 days 25 minutes'),
(4, 10, 2, 'TAB_SWITCH', 'Warning 1: Please remain on the assessment page.', 1, NOW() - INTERVAL '1 days 22 minutes'),
(5, 10, 2, 'TAB_SWITCH', 'Warning 2: Leaving the assessment page again may be recorded for teacher review.', 2, NOW() - INTERVAL '1 days 15 minutes'),
(6, 10, 2, 'FULLSCREEN_EXIT', 'Warning 3: Multiple activity events recorded. Teacher review required.', 3, NOW() - INTERVAL '1 days 8 minutes');

ALTER SEQUENCE warnings_warning_id_seq RESTART WITH 7;
