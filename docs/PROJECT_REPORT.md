# University Quiz & Assignment Management System (QAMS)
## Final Project Engineering Report & Academic Defense Document

---

## 1. Executive Summary
The **University Quiz & Assignment Management System (QAMS)** is a web-based academic assessment solution developed to centralize coursework distribution, timed examination, submission handling, grading, and behavioral activity review. Built using Python Flask, PostgreSQL, SQLAlchemy ORM, and Bootstrap 5, the system balances ease of demonstration with software engineering standards including 3NF database normalization, role-based access control, and defense against common web vulnerabilities.

---

## 2. Relational Database Design & Normalization (3NF)

The database schema conforms to **Third Normal Form (3NF)**:
1. **1NF Compliance**: All attributes contain atomic values. No repeating groups.
2. **2NF Compliance**: Every non-key attribute is fully functionally dependent on the entire primary key.
3. **3NF Compliance**: No non-key attribute is transitively dependent on the primary key.

```
+-------------------------------------------------------------------------------+
|                               QAMS ER DIAGRAM                                 |
+-------------------------------------------------------------------------------+

  +-------------------+
  |    departments    |
  |-------------------|
  | PK department_id  |<--------+
  |    department_name|         |
  |    department_code|         |
  +-------------------+         |
            |                   |
            | 1:N               | 1:N
            v                   |
  +-------------------+         |
  |       users       |         |
  |-------------------|         |
  | PK user_id        |         |
  |    name           |         |
  |    email (UQ)     |         |
  |    password_hash  |         |
  |    role           |         |
  |    reg_number (UQ)|         |
  | FK department_id -+         |
  |    status         |         |
  +-------------------+         |
    |          |                |
    | 1:N      | 1:N            |
    |          v                |
    |    +-------------------+  |
    |    |      courses      |  |
    |    |-------------------|  |
    |    | PK course_id      |  |
    |    |    course_code    |  |
    |    |    course_name    |  |
    |    | FK department_id -+--+
    |    | FK teacher_id     |
    |    +-------------------+
    |      |         |
    |      | 1:N     | 1:N
    |      v         v
    |    +-------------------+       +-------------------+
    |    |    enrollments    |       |    assessments    |
    |    |-------------------|       |-------------------|
    |    | PK enrollment_id  |       | PK assessment_id  |
    |    | FK student_id     |       | FK course_id      |
    +--->| FK course_id      |       | FK teacher_id     |
         +-------------------+       |    title          |
                                     |    assessment_type|
                                     |    total_marks    |
                                     |    start_time     |
                                     |    deadline       |
                                     |    time_limit_min |
                                     +-------------------+
                                       |      |       |
                       +---------------+      |       +---------------+
                       | 1:N                  | 1:N                   | 1:N
                       v                      v                       v
             +-------------------+  +-------------------+   +-------------------+
             |    submissions    |  |   activity_logs   |   |     warnings      |
             |-------------------|  |-------------------|   |-------------------|
             | PK submission_id  |  | PK log_id         |   | PK warning_id     |
             | FK assessment_id  |  | FK student_id     |   | FK student_id     |
             | FK student_id     |  | FK assessment_id  |   | FK assessment_id  |
             |    file_path      |  |    event_type     |   |    warning_type   |
             |    submitted_at   |  |    event_time     |   |    warning_message|
             |    status         |  |    ip_address     |   |    warning_count  |
             |    is_late        |  +-------------------+   +-------------------+
             |    marks          |
             +-------------------+
                       |
                       | 1:1
                       v
             +-------------------+
             |      grades       |
             |-------------------|
             | PK grade_id       |
             | FK submission_id  |
             | FK teacher_id     |
             |    marks          |
             |    feedback       |
             +-------------------+
```

---

## 3. System Architecture & Module Implementation

### 3.1 Modular Layered Architecture
- **Presentation Layer**: HTML5, CSS3, Bootstrap 5, Chart.js, and Jinja2 templates.
- **Routing & Controller Layer**: Modular Flask Blueprints (`auth`, `admin`, `teacher`, `student`, `assessment`, `submission`).
- **Service Layer**: Decoupled business logic (`AuthService`, `AssessmentService`, `SubmissionService`, `GradingService`, `ActivityService`).
- **Data Persistence Layer**: SQLAlchemy 2.0 ORM over PostgreSQL (with SQLite zero-config development fallback).

### 3.2 Key System Workflows
1. **Submission & Deadline Processing**: Server compares `datetime.now()` with `assessment.deadline`. If current time exceeds the deadline, the submission is recorded with `is_late = True` and status `LATE`.
2. **Academic Integrity Monitoring**: The client JavaScript engine listens for Visibility API tab switches, focus changes, clipboard events, and fullscreen exits. Events are logged asynchronously to `activity_logs`, while warnings increment up to threshold levels.
3. **Timer System**: Time calculations use server timestamps rather than local counters, preventing clock resets on page reload. At `00:00`, attempts are automatically submitted as `AUTO_SUBMITTED`.

---

## 4. Security Verification
- **IDOR Protection**: Validated on every submission endpoint via `verify_submission_ownership()`.
- **RBAC**: Protected using custom `@role_required`, `@admin_required`, `@teacher_required`, and `@student_required` decorators.
- **Input & File Security**: Filenames sanitized with `secure_filename()` and checked against `.pdf`/`.docx` allowlists.

---

## 5. Conclusion & Future Work
QAMS provides a structured platform for university assessment workflows. Future enhancements outlined in the specification include:
- Plagiarism detection integration
- Question banks with auto-grading for multiple-choice quizzes
- Single Sign-On (SSO) via SAML/OAuth2
- Push and email notification delivery
