# QAMS Security Architecture & Threat Mitigation Blueprint

## 1. Overview
The University Quiz & Assignment Management System (QAMS) is engineered in compliance with OWASP Top 10 security standards, incorporating server-side authorization controls, strict file handling, parameterized queries, and session defenses.

---

## 2. Authentication & Session Security
- **Password Hashing**: Passwords are never stored in plaintext. QAMS utilizes Werkzeug's `scrypt` hashing algorithm with salt generation.
- **Session Protection**: Flask session cookies are configured with `HttpOnly = True` and `SameSite = 'Lax'` to prevent cookie theft via malicious third-party scripts.
- **Session Invalidation**: Calling `/logout` terminates the session and invalidates session keys.
- **Account State Verification**: Deactivated accounts (`status = 'INACTIVE'`) are refused login at the authentication boundary.

---

## 3. Server-Side Authorization & IDOR Defense (Section 38)
Client-side checks are never relied upon for access control. All access to submissions, assessments, and grade records is validated server-side:

### Submission Access Policy (`utils/security.py`)
```python
def verify_submission_ownership(submission, user):
    if user.is_admin():
        return True
    if user.is_student() and submission.student_id == user.user_id:
        return True
    if user.is_teacher() and submission.assessment.course.teacher_id == user.user_id:
        return True
    return False
```
- **Defense against IDOR**: Modifying the URL from `/submission/1` to `/submission/2` immediately yields an `HTTP 403 Forbidden` if the authenticated user is neither the owner nor the course instructor.

---

## 4. Secure File Upload Management (Section 39)
- **Extension Whitelisting**: Only `.pdf` and `.docx` extensions are allowed (`ALLOWED_EXTENSIONS = {'pdf', 'docx'}`). Executables (`.exe`, `.sh`, `.php`, `.py`) are rejected.
- **Path Traversal Protection**: User-supplied filenames are sanitized using Werkzeug's `secure_filename()` function and augmented with a random UUID suffix.
- **Isolated Directory Separation**: Uploads are segregated into `uploads/assignments/`, `uploads/quizzes/`, and `uploads/submissions/`.
- **Directory Traversal Verification**: Download routes verify that the requested absolute path resides strictly within the designated uploads folder.

---

## 5. Injection Prevention (SQLi & XSS)
- **SQL Injection**: All database queries are managed by SQLAlchemy ORM using parameterized queries. Raw string concatenations in SQL queries are strictly prohibited.
- **Cross-Site Scripting (XSS)**: Jinja2 auto-escaping is active across all template rendering. Dynamic student answers and teacher feedback are escaped by default.

---

## 6. Neutral Academic Integrity Logging Principle (Section 36)
QAMS distinguishes between **Observed Activity** and **Academic Misconduct**:
- Events such as `TAB_SWITCH`, `WINDOW_BLUR`, and `FULLSCREEN_EXIT` are logged as behavioral observations.
- OS notifications or accidental keystrokes can cause window blur without intent to cheat.
- The system presents factual data to authorized course instructors for human academic evaluation rather than issuing automated accusations.
