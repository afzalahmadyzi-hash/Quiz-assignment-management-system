# QAMS Test Plan & Quality Assurance Report

## 1. Automated Test Summary

The automated test suite covers unit and integration tests across all modules.

```
============================= test session starts =============================
platform win32 -- Python 3.15.0, pytest-9.1.1, pluggy-1.6.0
collected 14 items

tests/test_assessments.py::test_create_assignment PASSED                 [  7%]
tests/test_assessments.py::test_invalid_deadline_rejected PASSED         [ 14%]
tests/test_auth.py::test_login_success PASSED                            [ 21%]
tests/test_auth.py::test_login_invalid_password PASSED                   [ 28%]
tests/test_auth.py::test_login_inactive_user PASSED                      [ 35%]
tests/test_student_registration PASSED                                   [ 42%]
tests/test_auth.py::test_logout PASSED                                   [ 50%]
tests/test_courses.py::test_course_creation PASSED                       [ 57%]
tests/test_courses.py::test_student_enrollment PASSED                    [ 64%]
tests/test_security.py::test_idor_protection_submission_ownership PASSED [ 71%]
tests/test_security.py::test_file_upload_whitelist PASSED                [ 78%]
tests/test_security.py::test_role_access_restriction PASSED              [ 85%]
tests/test_submissions.py::test_submission_and_attempt_limit PASSED      [ 92%]
tests/test_submissions.py::test_grading_validation PASSED                [100%]

============================= 14 passed in 5.68s ==============================
```

---

## 2. Test Cases Overview

### 2.1 Authentication & Sessions (`tests/test_auth.py`)
- `test_login_success`: Verifies student login and redirect to the student dashboard.
- `test_login_invalid_password`: Confirms rejection of incorrect credentials.
- `test_login_inactive_user`: Confirms that deactivated accounts cannot log in.
- `test_student_registration`: Validates student self-registration flow.
- `test_logout`: Confirms session destruction and redirect to login.

### 2.2 Course Management (`tests/test_courses.py`)
- `test_course_creation`: Validates course persistence with department and instructor links.
- `test_student_enrollment`: Verifies many-to-many enrollments and prevents duplicate records.

### 2.3 Assessments (`tests/test_assessments.py`)
- `test_create_assignment`: Validates creation of assignments with total marks and time windows.
- `test_invalid_deadline_rejected`: Validates constraint that deadline must be after start time.

### 2.4 Submissions & Grading (`tests/test_submissions.py`)
- `test_submission_and_attempt_limit`: Validates submission recording and enforcement of maximum allowed attempts.
- `test_grading_validation`: Ensures teacher marks cannot be negative or exceed assessment total marks.

### 2.5 Security & Integrity (`tests/test_security.py`)
- `test_idor_protection_submission_ownership`: Confirms students cannot view other students' submissions.
- `test_file_upload_whitelist`: Rejects executable and script extensions (`.exe`, `.php`, `.py`, `.sh`), permitting only `.pdf` and `.docx`.
- `test_role_access_restriction`: Confirms students cannot access `/admin/*` routes (`403 Forbidden`).

---

## 3. How to Run the Test Suite

```bash
# Windows
$env:PYTHONPATH = "."; .\venv\Scripts\pytest.exe -v

# Linux / Kali Linux
PYTHONPATH=. pytest -v
```
