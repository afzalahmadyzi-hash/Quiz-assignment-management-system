# University Quiz & Assignment Management System (QAMS)

![QAMS System Workflow](static/images/architecture_workflow.png)

> **Academic Assessment & Coursework Evaluation Platform**  
> Built for Semester Projects, Capstone Demonstrations, and Academic Institutions.

---

## 1. Project Overview

The **University Quiz & Assignment Management System (QAMS)** is a web-based, role-governed academic evaluation platform engineered with **Python Flask**, **SQLAlchemy ORM**, **PostgreSQL** (with zero-config SQLite development mode), and a responsive **Bootstrap 5 & Chart.js** frontend.

QAMS provides a single unified portal for three target user roles:
1. **Administrators**: System-wide governance, account management, academic departments, course allocations, student enrollments, and global audit logging.
2. **Teachers / Instructors**: Course rosters, assignment creation, timed online quizzes, assessment PDF instruction uploads, evaluation/grading, feedback, and real-time academic integrity activity reviews.
3. **Students**: Enrolled coursework overview, assessment guidelines, PDF downloads, assignment submissions (PDF/DOCX), timed quiz attempts with auto-submission, countdown timer persistence, and marks/feedback inspection.

The enhancement layer also provides admin department/user CRUD with deletion safeguards, scoped student search, Question-Based/MCQ/Combined quiz authoring, one-question-per-page attempts with persisted answers, warning-limit termination, and professional semester/course-wise academic performance PDFs.

---

## 2. Core Architecture & Feature Matrix

| Module | Key Capabilities |
| :--- | :--- |
| **Authentication & RBAC** | Flask-Login secure sessions, Werkzeug password hashing (scrypt/pbkdf2), role restrictions (`ADMIN`, `TEACHER`, `STUDENT`), account status toggling (`ACTIVE`, `INACTIVE`). |
| **Course Management** | Normalized 3NF relationships across Departments, Instructors, Courses, and Student Enrollments. |
| **Assessment Engine** | Unified assessment repository for both Coursework Assignments and Timed Quizzes. Supports start/end times, deadlines, allowed attempt limits, and PDF instruction distribution. |
| **Submission & Grading** | Whitelisted file handling (`.pdf`, `.docx`), late submission detection (`SUBMITTED` vs. `LATE`), attempt tracking, server-side score validation (`0 <= marks <= total_marks`), and structured feedback. |
| **Academic-Integrity Monitoring** | Client-side event logging during active quizzes: `TAB_SWITCH`, `WINDOW_BLUR`, `WINDOW_FOCUS`, `COPY_ATTEMPT`, `PASTE_ATTEMPT`, `CUT_ATTEMPT`, `RIGHT_CLICK`, `FULLSCREEN_EXIT`. |
| **Persistent Quiz Timer** | Countdown timer calculated from server timestamps. Reopening or refreshing the browser does **not** reset the clock. Automatically submits and marks attempts as `AUTO_SUBMITTED` at `00:00`. |
| **Reporting & Dashboards** | Dynamic Chart.js charts, departmental student distribution, submission statuses, class averages, highest/lowest scores, and filtered landscape PDF reports with one row per student and one column per assessment. |

---

## 3. Demo Accounts (Development Only)

Out-of-the-box demo credentials (available as 1-click buttons on the login screen):

| Role | Email Address | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin@example.com` | `admin123` | Full administrative control, departments, users, courses |
| **Teacher** | `teacher@example.com` | `teacher123` | Dr. Sarah Johnson (CS-301 Instructor) |
| **Student** | `student@example.com` | `student123` | Anees Student (`CS-2023-001`, CS Dept) |

> *Note: All sample user passwords for other generated students and faculty members are initialized to `password123`.*

---

## 4. Quick Start Guide

### Clean Windows setup

From the folder containing `app.py`, run:

```powershell
python -m venv venv
.\venv\Scripts\activate
python -m pip install -r requirements.txt
python setup_demo.py
python app.py
```

Open `http://127.0.0.1:5000`. The login page includes working one-click demo buttons:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@example.com` | `admin123` |
| Teacher | `teacher@example.com` | `teacher123` |
| Student | `student@example.com` | `student123` |

Run `python setup_demo.py` again whenever you want to reset the local database.

### Windows (PowerShell)
```powershell
# 1. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# 2. Install required packages
pip install -r requirements.txt

# 3. Initialize and seed database
flask init-db
flask seed-db

# 4. Run application
python app.py
```

### Linux / Kali Linux (Bash)
```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize and seed database
flask init-db
flask seed-db

# 4. Run application
python app.py
```

Open your browser at: **`http://127.0.0.1:5000`**

---

## 5. PostgreSQL Production Setup

1. Create database in PostgreSQL:
   ```sql
   CREATE DATABASE qams;
   ```
2. Configure `.env`:
   ```ini
   DATABASE_URL=postgresql://postgres:your_password@localhost:5432/qams
   SECRET_KEY=your_production_secret_key
   ```
3. Load normalized schema, views, and seed data:
   ```bash
   psql -U postgres -d qams -f database/schema.sql
   psql -U postgres -d qams -f database/views.sql
   psql -U postgres -d qams -f database/seed.sql
   ```

---

## 6. Running Automated Tests

Run the test suite via pytest:
```bash
# Windows
$env:PYTHONPATH = "."; .\venv\Scripts\pytest.exe -v

# Linux / Kali Linux
PYTHONPATH=. pytest -v
```

All 14 unit and integration tests verify:
- Authentication & Session Lifecycle
- Role Restrictions & RBAC
- Course & Enrollment Constraints
- Assessment Timing & Deadline Validation
- Submission Processing & Attempt Enforcements
- Teacher Scoring & Input Restrictions
- IDOR Protection & File Upload Whitelisting

---

## 7. Project Structure

```
QAMS/
├── app.py                      # Application entry point, factory & CLI
├── config.py                   # Configuration & database selector
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── .gitignore                  # Security & build exclusions
├── models/                     # SQLAlchemy 3NF models
│   ├── user.py                 # Users & authentication
│   ├── department.py           # Academic faculties
│   ├── course.py               # Course definitions
│   ├── enrollment.py           # Student course rosters
│   ├── assessment.py           # Assignments & Quizzes
│   ├── submission.py           # Submissions & attempt records
│   ├── grade.py                # Grades & teacher remarks
│   ├── activity_log.py         # Integrity monitoring events
│   ├── warning.py              # Behavioral warning alerts
│   └── quiz_question.py        # MCQ question bank
├── routes/                     # Blueprint controllers
│   ├── auth.py                 # Login, register, logout
│   ├── admin.py                # System management
│   ├── teacher.py              # Courses, submissions, grading
│   ├── student.py              # Student dashboard, course view
│   ├── assessment.py           # Assessment creator & quiz taker
│   └── submission.py           # Uploads & monitoring API
├── services/                   # Business logic layer
├── utils/                      # Decorators, security, validators
├── templates/                  # Bootstrap 5 Jinja2 templates
├── static/                     # CSS, JS (integrity engine), assets
├── database/                   # PostgreSQL schema, seed & views
├── docs/                       # Project blueprints & manuals
└── tests/                      # Automated test suite
```

---

## 8. Documentation Index

- [Installation & Deployment Guide](docs/INSTALLATION.md)
- [User Manual](docs/USER_MANUAL.md)
- [API & Route Documentation](docs/ROUTES_API.md)
- [Security Architecture & IDOR Controls](docs/SECURITY.md)
- [Academic Integrity & Activity Monitoring Blueprint](docs/ACADEMIC_INTEGRITY.md)
- [Test Plan & Verification Report](docs/TESTING.md)
- [Final Project Report](docs/PROJECT_REPORT.md)
