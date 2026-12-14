# QAMS User Manual & Operation Guide

This guide details the step-by-step operations for each user role in QAMS.

---

## 1. Administrator Operations

### Accessing the Admin Dashboard
- Navigate to `/admin/dashboard` after signing in with administrator credentials.
- View system summary metrics: Total Students, Teachers, Departments, Courses, Assessments, Submissions, Active Accounts, and Inactive Accounts.
- Review charts for student departmental distributions and submission status breakdowns.

### Managing Users
- Go to `/admin/users`.
- Use role tabs (`All Users`, `Teachers`, `Students`, `Administrators`) to filter accounts.
- Click **Add New User** to provision a faculty member or student.
- Click **Deactivate** or **Activate** to control account status. Deactivated users cannot log in.

### Managing Departments
- Go to `/admin/departments`.
- View all active departments, faculty member counts, and associated courses.
- Click **Add Department** to register a new academic department.

### Managing Courses
- Go to `/admin/courses`.
- View course codes, assigned instructors, and enrolled student counts.
- Click **Add Course** to create a course offering and assign an instructor.

### Managing Student Enrollments
- Go to `/admin/enrollments`.
- Review existing enrollments.
- Click **Enroll Student** to enroll a registered student into a course offering.

---

## 2. Instructor / Teacher Operations

### Instructor Dashboard
- Access `/teacher/dashboard`.
- Review summary statistics: My Courses, Total Students, Active Assignments, Active Quizzes, Submissions Pending Review, and Graded Submissions.
- Review the recent submission queue, upcoming assessment deadlines, and recent academic integrity activity alerts.

### Creating an Assessment
- Click **Create Assignment** or **Create Timed Quiz** from the navigation bar.
- Provide:
  - Title and course assignment
  - Instructions / description
  - Optional: Upload a PDF file with detailed problem instructions
  - Total marks (e.g. 20)
  - Start date/time and submission deadline
  - For quizzes: Time limit in minutes (e.g. 30)
  - Allowed attempts (default: 1)
- Click **Save Assessment**.

### Grading Submissions
- Go to `/teacher/submissions`.
- Filter by assessment or status (`SUBMITTED`, `LATE`, `AUTO_SUBMITTED`, `GRADED`).
- Click **Grade / Review** on any submission.
- Download the student's submitted PDF/DOCX file or review quiz text responses.
- Enter numerical marks (validated to ensure `0 <= marks <= total_marks`).
- Write qualitative feedback.
- Click **Save Grade & Feedback**.

### Reviewing Academic Integrity Activity
- Go to `/teacher/activity-logs`.
- Filter by specific assessment or event type (`TAB_SWITCH`, `COPY_ATTEMPT`, `FULLSCREEN_EXIT`, etc.).
- Review timestamped log entries and warnings issued during student quiz sessions.

### Academic Analytics & Reports
- Go to `/teacher/reports`.
- View Course Overview reports and Assessment Evaluation & Scoring reports.
- Click **Print / Export Report** to generate a printable report.

---

## 3. Student Operations

### Student Dashboard
- Access `/student/dashboard`.
- Review summary statistics: My Courses, Active Assignments, Active Quizzes, Pending Tasks, Completed Assessments.
- View the assessment table: Assessment title, course, total marks, deadline, current status, and action button.

### Submitting an Assignment
- In the assessment table, click **Open** next to an assignment.
- View teacher instructions and download the instruction PDF.
- Select your solution document (PDF or DOCX format).
- Click **Submit Assignment**.
- If submitted after the deadline, the status is automatically recorded as `LATE`.

### Taking a Timed Quiz
- In the assessment table, click **Start Quiz**.
- The assessment monitoring engine activates:
  - Countdown timer displays time remaining.
  - Fullscreen button expands view.
  - Tab switching or leaving the page triggers a warning dialog.
  - Copying, cutting, or pasting is restricted.
  - Right-click context menus are disabled.
- Type answers into the response workspace.
- Click **Submit Quiz Attempt**.
- If the countdown reaches `00:00`, the system automatically locks answers and records the submission as `AUTO_SUBMITTED`.

### Viewing Results and Feedback
- Access `/student/history`.
- Inspect graded submissions to see marks awarded and teacher feedback.
