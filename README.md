# MediCore — Flask Hospital Management System

A professional, full-featured hospital management system built with Flask and SQLite. Manage patients, staff, appointments, and medical records through a clean, responsive web interface.

## Features

- **Dashboard** — Live overview statistics (patients, staff, today's appointments, recent activity)
- **Patient Registry** — Register, view, edit, search, and delete patients with blood type tracking
- **Staff Directory** — Manage doctors, nurses, technicians, and admin staff with specializations
- **Appointment Scheduling** — Book appointments with real-time conflict detection per staff member
- **Medical Records** — Create and track diagnoses, treatment plans, and prescriptions per patient
- **Responsive Design** — Works on desktop, tablet, and mobile
- **Form Validation** — Server-side validation with clear inline error messages
- **Flash Messages** — User feedback on all CRUD operations
- **Sample Data** — Pre-loaded with 6 patients, 6 staff, 6 appointments, 4 medical records

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.9+, Flask 3.0 |
| Database | SQLite (via built-in `sqlite3`) |
| Forms | Flask-WTF, WTForms |
| Frontend | Custom CSS (no Bootstrap dependency), vanilla JS |
| Templates | Jinja2 |

## Setup & Run

### 1. Clone / navigate to the project directory

```bash
cd flask-hospital-management-skill
```

### 2. Create and activate a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate      # macOS/Linux
# venv\Scripts\activate       # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

The SQLite database (`hospital.db`) is created automatically on first run, along with sample data.

## Project Structure

```
flask-hospital-management-skill/
├── app.py                  # Flask application + all routes
├── models.py               # SQLite database init, CRUD functions
├── forms.py                # WTForms form definitions + validation
├── requirements.txt
├── .gitignore
├── hospital.db             # Auto-created SQLite database (git-ignored)
├── static/
│   ├── css/style.css       # Custom CSS — sidebar layout, cards, tables
│   └── js/main.js          # Mobile sidebar, flash auto-dismiss, delete confirm
└── templates/
    ├── base.html           # Sidebar layout, topbar, flash messages
    ├── dashboard.html      # Stats grid + recent patients + upcoming appointments
    ├── patients/
    │   ├── list.html       # Searchable patient table
    │   ├── form.html       # Add / edit form
    │   └── view.html       # Patient profile + linked appointments & records
    ├── staff/
    │   ├── list.html       # Filterable staff directory
    │   └── form.html       # Add / edit form
    ├── appointments/
    │   ├── list.html       # Filterable appointment schedule
    │   └── form.html       # Book / edit form
    └── records/
        ├── list.html       # Searchable records table
        ├── form.html       # Add / edit form
        └── view.html       # Full record detail view
```

## Database Schema

```sql
patients       (id, name, age, gender, phone, address, blood_type, created_date)
staff          (id, name, role, specialization, phone, email)
appointments   (id, patient_id, staff_id, date, time, status, notes)
medical_records(id, patient_id, staff_id, diagnosis, treatment, prescription, date)
```

## Screenshots Description

**Dashboard** — A two-column layout with six statistic cards at the top (patients, staff, doctors, today's appointments, medical records, total appointments) and two panels below: "Recent Patients" table and "Upcoming Appointments" table. Quick-action buttons at the bottom.

**Patient List** — A searchable data table with avatar initials, patient details (name, age, gender, blood type, phone), registration date, and action buttons (view/edit/delete).

**Patient Profile** — Full-width detail card with personal information grid, followed by two sub-tables for the patient's appointments and medical records, with contextual action buttons.

**Appointment Schedule** — Filterable table with status badges (color-coded: blue for Scheduled, green for Completed, red for Cancelled) and conflict-checking on creation.

**Medical Record Detail** — Color-bordered panels for Diagnosis (red left border), Treatment Plan (green), and Prescription (blue), styled for clinical readability.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `hospital-mgmt-dev-secret-2024` | Flask session/CSRF secret — override in production |

## Notes

- The app uses SQLite with `PRAGMA foreign_keys = ON` — cascading deletes are active (deleting a patient removes their appointments and records).
- No external API keys or services required.
- For production, swap SQLite for PostgreSQL and set a real `SECRET_KEY`.
