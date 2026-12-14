# QAMS Routes & API Reference

## 1. Authentication Routes (`/`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET`, `POST` | `/login` | Public | User authentication and role-based redirect |
| `GET`, `POST` | `/register` | Public | Student account registration |
| `GET` | `/logout` | Authenticated | Terminates user session |

---

## 2. Administrator Routes (`/admin`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/admin/dashboard` | ADMIN | Administrator control center & analytics |
| `GET`, `POST` | `/admin/users` | ADMIN | List users or provision new accounts |
| `POST` | `/admin/users/<id>/toggle-status` | ADMIN | Toggle user active/inactive state |
| `GET`, `POST` | `/admin/departments` | ADMIN | List or create academic departments |
| `GET`, `POST` | `/admin/courses` | ADMIN | List courses, create course, assign teacher |
| `GET`, `POST` | `/admin/enrollments` | ADMIN | View or create student course enrollments |
| `POST` | `/admin/enrollments/<id>/delete`| ADMIN | Remove/drop a student enrollment |
| `GET` | `/admin/logs` | ADMIN | View global system audit and activity logs |

---

## 3. Instructor Routes (`/teacher`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/teacher/dashboard` | TEACHER | Instructor metrics, queues, alerts |
| `GET` | `/teacher/courses` | TEACHER | Courses assigned to current instructor |
| `GET` | `/teacher/courses/<id>/students`| TEACHER | Enrolled student roster for a course |
| `GET` | `/teacher/assessments` | TEACHER | Filter and manage instructor assessments |
| `GET` | `/teacher/submissions` | TEACHER | Review student submissions across courses |
| `GET` | `/teacher/activity-logs` | TEACHER | Dedicated academic integrity monitoring dashboard |
| `GET` | `/teacher/reports` | TEACHER | Course and assessment analytical reports |

---

## 4. Student Routes (`/student`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/student/dashboard` | STUDENT | Student assessment overview and upcoming tasks |
| `GET` | `/student/courses` | STUDENT | Student enrolled courses |
| `GET` | `/student/history` | STUDENT | Historical submissions, marks, and feedback |

---

## 5. Assessment Routes (`/assessment`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET`, `POST` | `/assessment/create` | TEACHER | Create an assignment or quiz with PDF instructions |
| `GET` | `/assessment/<id>` | Authorized | Assessment detail page, instructions, and submissions |
| `GET` | `/assessment/<id>/take` | STUDENT | Interactive timed quiz engine with monitoring |
| `GET` | `/assessment/<id>/download` | Authorized | Secure download of teacher instruction PDF |
| `POST` | `/assessment/<id>/delete` | TEACHER/ADMIN | Delete an assessment |

---

## 6. Submission & Monitoring Routes (`/submission`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/submission/upload/<id>` | STUDENT | Upload assignment file (PDF/DOCX) |
| `POST` | `/submission/quiz-submit/<id>`| STUDENT | Submit quiz attempt (manual or auto-submit) |
| `GET` | `/submission/<id>` | Authorized | View submission details and marks (IDOR protected) |
| `POST` | `/submission/<id>/grade` | TEACHER | Enter marks and qualitative feedback |
| `GET` | `/submission/<id>/download` | Authorized | Secure download of student's uploaded solution |
| `POST` | `/submission/log-event` | STUDENT | JSON API endpoint to log client activity events |
| `POST` | `/submission/record-warning` | STUDENT | JSON API endpoint to log and increment warnings |
