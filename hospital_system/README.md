# MediCare HMS — Hospital Management System

A full end-to-end **multi-role Hospital Management System** built with:
- **Python 3** — business logic (appointment conflict checks, billing totals, auto-status handling)
- **Django** — backend framework (models, views, forms, auth, admin)
- **SQL** (via Django ORM, SQLite by default — swappable to MySQL/PostgreSQL) — relational schema
- **HTML, CSS, and vanilla JavaScript only** — no frontend framework or library of any kind
  (no Bootstrap, no jQuery, no CDN dependencies). All styling is a hand-written stylesheet
  at `static/css/style.css`, and all interactivity (mobile nav toggle, dismissible alerts,
  submit-button UX) is in `static/js/main.js`.

## Features

### Roles
| Role | What they can do |
|---|---|
| **Admin** | Dashboard with stats (doctors, patients, revenue, appointments), manage departments, create doctor/receptionist accounts, edit doctor profiles, view all patients & appointments |
| **Doctor** | View today's/upcoming appointments, open a patient's appointment, mark it completed, write a prescription (diagnosis + medicines + notes) |
| **Receptionist** | Book appointments on behalf of any patient, view today's schedule, generate/manage bills, view all appointments |
| **Patient** | Self-register, book/cancel their own appointments, view appointment history, view prescriptions & bills, edit their profile |

### Core technical features
- **Custom multi-role `User` model** (`accounts.User`) with a `role` field (Admin/Doctor/Receptionist/Patient) — one auth table, four experiences.
- **Role-based access control** via a `@role_required(...)` decorator on every view.
- **Double-booking prevention** — enforced at *two* levels:
  1. Application-level: `Appointment.clean()` raises a friendly form error.
  2. Database-level: a `UniqueConstraint` on `(doctor, date, time)` (excluding cancelled) guarantees it even under race conditions.
- **Automatic bill total calculation** (`consultation_fee + additional_charges`) and automatic `paid_at` timestamp when marked Paid.
- **Django Admin** fully wired for power-user data management.
- **Seed command** (`seed_demo_data`) to populate departments, doctors, a receptionist, and a patient with working demo logins.

## Database Schema (ER overview)

```
User (custom, role: ADMIN/DOCTOR/RECEPTIONIST/PATIENT)
 ├── DoctorProfile (1:1)  ── department: FK → Department
 └── PatientProfile (1:1)

Department 1───* DoctorProfile

DoctorProfile 1───* Appointment *───1 PatientProfile
Appointment 1───1 Prescription
Appointment 1───1 Bill
```

## Project Structure
```
hospital_system/
├── accounts/          # custom User model, signup/login views, forms
├── core/               # Department, DoctorProfile, PatientProfile,
│                        # Appointment, Prescription, Bill + all business views
│   └── management/commands/seed_demo_data.py
├── templates/          # Plain HTML templates (accounts/ + core/)
├── static/
│   ├── css/style.css    # Hand-written CSS (no framework)
│   └── js/main.js       # Vanilla JS (nav toggle, alerts, form UX)
├── hms_project/         # settings.py, urls.py
├── manage.py
└── requirements.txt
```

## Setup Instructions

1. **Create a virtual environment & install dependencies**
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run migrations**
   ```bash
   python manage.py migrate
   ```

3. **(Optional but recommended) Seed demo data** — creates departments, an
   admin superuser, 3 doctors, a receptionist, and a patient:
   ```bash
   python manage.py seed_demo_data
   ```

4. **Run the server**
   ```bash
   python manage.py runserver
   ```
   Visit `http://127.0.0.1:8000/`

### Demo Credentials (after seeding)
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin12345` |
| Doctor (Cardiology) | `drjohn` | `doctor12345` |
| Doctor (Pediatrics) | `drpriya` | `doctor12345` |
| Doctor (Orthopedics) | `drkhan` | `doctor12345` |
| Receptionist | `reception1` | `reception12345` |
| Patient | `patient1` | `patient12345` |

You can also sign up as a new patient directly from the **Sign Up** page.

## Suggested Demo Flow (for a presentation/viva)
1. Log in as **patient1** → Book Appointment → select a doctor, date, time.
2. Log out, log in as **reception1** → see the new appointment on the dashboard,
   generate a bill for a completed visit.
3. Log out, log in as **drjohn** → open the appointment, mark it *Completed*,
   add a prescription.
4. Log out, log in as **admin** → view dashboard stats (revenue, doctor count,
   today's appointments), add a new Department, create a new Doctor account.

## Extending This Project
Ideas if you want to take it further for a resume/portfolio piece:
- Swap SQLite for PostgreSQL/MySQL (`DATABASES` in `settings.py`) for a production-style DB.
- Add Django REST Framework endpoints to expose the same data as a JSON API.
- Add Celery + email/SMS notifications for appointment confirmations and reminders.
- Add a patient-facing PDF export of prescriptions/bills (e.g. via `reportlab` or `weasyprint`).
- Deploy on Render/Railway/PythonAnywhere with `gunicorn` + `whitenoise` for static files.

## Notes on Security for Production
This is a learning/portfolio project. Before any real deployment:
- Set `DEBUG = False` and a real `SECRET_KEY` (from an environment variable).
- Restrict `ALLOWED_HOSTS` to your actual domain.
- Use HTTPS and a production database (PostgreSQL recommended).
- Never store real patient data in a project like this without proper HIPAA/compliance review.
