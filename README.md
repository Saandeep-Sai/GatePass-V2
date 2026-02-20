# Gate Pass Management System

QR Code–based hierarchical gate pass system. Supports three roles: **Student**, **Faculty**, and **HOD** with a structured approval workflow.

## Approval Workflow

```
Student Request:  Student → Faculty Approval → HOD Approval → QR Generated
Faculty Request:  Faculty → HOD Approval → QR Generated
```

### Status Flow

| Role | Statuses |
|------|----------|
| Student Request | `pending_faculty` → `pending_hod` → `approved` / `rejected` |
| Faculty Request | `pending_hod` → `approved` / `rejected` |

## Tech Stack

- **Backend**: Python Flask (modular Blueprint architecture)
- **Database**: Firebase Firestore
- **Auth**: bcrypt password hashing + session-based auth
- **QR**: qrcode + HMAC-SHA256 validation tokens
- **Frontend**: Bootstrap 5, Inter font, responsive dashboards
- **Security**: Flask-WTF CSRF protection, role-based decorators

## Project Structure

```
app/
├── __init__.py          # App factory, Firebase init
├── routes/              # Blueprint route modules
│   ├── auth_routes.py   # Login/logout
│   ├── student_routes.py
│   ├── faculty_routes.py
│   └── hod_routes.py
├── services/            # Business logic
│   ├── firestore_service.py
│   ├── approval_service.py
│   └── qr_service.py
├── models/              # Document schemas
│   ├── user_model.py
│   └── request_model.py
└── utils/               # Auth & decorators
    ├── auth_utils.py
    └── decorators.py
templates/               # Jinja2 templates
scripts/                 # Data seeding scripts
```

## Setup

### 1. Prerequisites

- Python 3.10+
- Firebase project with Firestore enabled
- `firebase_config.json` service account key in project root

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Seed Data

```bash
# Generate 25 synthetic faculty + 1 HOD
python scripts/seed_faculty.py

# Import students from XLSX (or generate sample students)
python scripts/import_students.py
```

### 4. Run

```bash
python run.py
```

Visit `http://localhost:5000`

### Default Credentials

| Role | Username | Password |
|------|----------|----------|
| HOD | HOD001 | password123 |
| Faculty | FAC2000 | password123 |
| Student | 20CSM10001 | student123 |

## Firestore Collections

| Collection | Key Fields |
|------------|------------|
| `students` | `student_id`, `name`, `department`, `year`, `email`, `password`, `faculty_id` |
| `faculty` | `faculty_id`, `name`, `department`, `email`, `password` |
| `hod` | `hod_id`, `name`, `department`, `email`, `password` |
| `requests` | `requested_by`, `role`, `status`, `reason`, `out_time`, `in_time`, `qr_used`, etc. |

## Dashboards

- **Student**: Submit requests, track status, view QR codes for approved permits
- **Faculty**: Approve/reject student requests, submit own leave requests, view QR codes
- **HOD**: Approve/reject all requests, view history, scan & validate QR codes

## Security

- Passwords hashed with **bcrypt**
- CSRF protection via **Flask-WTF**
- Role-based route protection (`@login_required`, `@role_required`)
- QR codes include **HMAC-SHA256** validation tokens
- Single-use QR enforcement
