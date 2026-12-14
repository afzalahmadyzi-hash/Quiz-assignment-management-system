# QAMS Installation & Local Deployment Guide

## Prerequisites
- **Python**: Version 3.10+ (Tested with Python 3.15)
- **PostgreSQL**: Version 14+ (Tested with PostgreSQL 18.6) or SQLite (built-in fallback)
- **Web Browser**: Chrome, Firefox, Edge, or Chromium
- **Git**

---

## 1. Local Setup on Windows

### Step 1: Clone or Navigate to the Workspace
```powershell
cd "d:\real projects\anti"
```

### Step 2: Create and Activate Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### Step 3: Install Required Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```
For default instant development, `.env` is configured to use `sqlite:///qams.db` or PostgreSQL.

### Step 5: Initialize Database & Sample University Data
```powershell
flask init-db
flask seed-db
```

### Step 6: Start Application
```powershell
python app.py
```
Open **`http://127.0.0.1:5000`** in your browser.

---

## 2. Local Setup on Linux / Kali Linux

### Step 1: Open Terminal and Navigate to Directory
```bash
cd /path/to/anti
```

### Step 2: Create and Activate Python Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
```bash
cp .env.example .env
```

### Step 5: Initialize & Seed Database
```bash
flask init-db
flask seed-db
```

### Step 6: Launch Flask Server
```bash
python app.py
```
Access the application at **`http://127.0.0.1:5000`**.

---

## 3. PostgreSQL Database Setup

If configuring directly against a PostgreSQL database server:

```bash
# 1. Connect to PostgreSQL server
psql -U postgres

# 2. Create target database
CREATE DATABASE qams;
\q

# 3. Execute normalized SQL schema and seed data
psql -U postgres -d qams -f database/schema.sql
psql -U postgres -d qams -f database/views.sql
psql -U postgres -d qams -f database/seed.sql
```

Then update `.env`:
```ini
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/qams
```
Restart `python app.py`.

---

## 4. Verification Checklist

1. Open `http://127.0.0.1:5000/login`
2. Click **Admin** demo button and sign in.
3. Verify metrics cards on `/admin/dashboard`.
4. Sign out and sign in as **Teacher** (`teacher@example.com`).
5. Open an assessment or create a new quiz.
6. Sign out and sign in as **Student** (`student@example.com`).
7. Test the timed quiz interface with countdown timer and integrity monitoring alerts.
