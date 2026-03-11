import sqlite3
from datetime import datetime, date
import os

DATABASE = 'hospital.db'


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT NOT NULL,
        phone TEXT NOT NULL,
        address TEXT,
        blood_type TEXT,
        created_date TEXT NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS staff (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        role TEXT NOT NULL,
        specialization TEXT,
        phone TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        staff_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Scheduled',
        notes TEXT,
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (staff_id) REFERENCES staff(id) ON DELETE CASCADE
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS medical_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        staff_id INTEGER NOT NULL,
        diagnosis TEXT NOT NULL,
        treatment TEXT NOT NULL,
        prescription TEXT,
        date TEXT NOT NULL,
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (staff_id) REFERENCES staff(id) ON DELETE CASCADE
    )''')

    conn.commit()
    conn.close()


def seed_sample_data():
    conn = get_db()
    c = conn.cursor()

    # Check if already seeded
    c.execute("SELECT COUNT(*) FROM patients")
    if c.fetchone()[0] > 0:
        conn.close()
        return

    # Sample staff
    staff_data = [
        ('Dr. Sarah Mitchell', 'Doctor', 'Cardiology', '555-0101', 'sarah.mitchell@hospital.com'),
        ('Dr. James Chen', 'Doctor', 'Neurology', '555-0102', 'james.chen@hospital.com'),
        ('Dr. Priya Sharma', 'Doctor', 'Pediatrics', '555-0103', 'priya.sharma@hospital.com'),
        ('Dr. Robert Davis', 'Doctor', 'Orthopedics', '555-0104', 'robert.davis@hospital.com'),
        ('Nurse Emma Wilson', 'Nurse', 'General Care', '555-0201', 'emma.wilson@hospital.com'),
        ('Nurse Carlos Rivera', 'Nurse', 'ICU', '555-0202', 'carlos.rivera@hospital.com'),
    ]
    c.executemany('INSERT INTO staff (name, role, specialization, phone, email) VALUES (?,?,?,?,?)', staff_data)

    # Sample patients
    patients_data = [
        ('Alice Johnson', 34, 'Female', '555-1001', '123 Oak Street, Springfield', 'O+', '2024-01-15'),
        ('Bob Williams', 52, 'Male', '555-1002', '456 Elm Avenue, Riverdale', 'A+', '2024-02-20'),
        ('Carol Martinez', 28, 'Female', '555-1003', '789 Pine Road, Lakewood', 'B-', '2024-03-05'),
        ('David Brown', 67, 'Male', '555-1004', '321 Maple Drive, Hillcrest', 'AB+', '2024-04-10'),
        ('Eva Thompson', 45, 'Female', '555-1005', '654 Cedar Lane, Westview', 'O-', '2024-05-18'),
        ('Frank Garcia', 31, 'Male', '555-1006', '987 Birch Court, Eastside', 'A-', '2024-06-22'),
    ]
    c.executemany('INSERT INTO patients (name, age, gender, phone, address, blood_type, created_date) VALUES (?,?,?,?,?,?,?)', patients_data)

    # Sample appointments
    appointments_data = [
        (1, 1, '2026-03-15', '09:00', 'Scheduled', 'Annual cardiac checkup'),
        (2, 2, '2026-03-15', '10:30', 'Scheduled', 'Follow-up neurological exam'),
        (3, 3, '2026-03-16', '14:00', 'Scheduled', 'Pediatric consultation'),
        (4, 4, '2026-03-17', '11:00', 'Scheduled', 'Knee pain evaluation'),
        (5, 1, '2026-03-10', '09:30', 'Completed', 'Hypertension review'),
        (6, 2, '2026-03-11', '15:00', 'Cancelled', 'General checkup'),
    ]
    c.executemany('INSERT INTO appointments (patient_id, staff_id, date, time, status, notes) VALUES (?,?,?,?,?,?)', appointments_data)

    # Sample medical records
    records_data = [
        (1, 1, 'Hypertension Stage 1', 'Lisinopril 10mg daily, low-sodium diet', 'Lisinopril 10mg', '2026-03-10'),
        (2, 2, 'Tension Headache', 'Ibuprofen 400mg as needed, stress management', 'Ibuprofen 400mg', '2026-02-28'),
        (3, 3, 'Upper Respiratory Infection', 'Amoxicillin 500mg twice daily for 7 days', 'Amoxicillin 500mg', '2026-02-15'),
        (4, 4, 'Osteoarthritis - Right Knee', 'Physical therapy, Naproxen 250mg as needed', 'Naproxen 250mg', '2026-03-01'),
    ]
    c.executemany('INSERT INTO medical_records (patient_id, staff_id, diagnosis, treatment, prescription, date) VALUES (?,?,?,?,?,?)', records_data)

    conn.commit()
    conn.close()


# ── Patient CRUD ──────────────────────────────────────────────────────────────

def get_all_patients(search=None):
    conn = get_db()
    if search:
        rows = conn.execute(
            "SELECT * FROM patients WHERE name LIKE ? OR phone LIKE ? ORDER BY created_date DESC",
            (f'%{search}%', f'%{search}%')
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM patients ORDER BY created_date DESC").fetchall()
    conn.close()
    return rows


def get_patient(patient_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM patients WHERE id=?", (patient_id,)).fetchone()
    conn.close()
    return row


def create_patient(data):
    conn = get_db()
    conn.execute(
        "INSERT INTO patients (name, age, gender, phone, address, blood_type, created_date) VALUES (?,?,?,?,?,?,?)",
        (data['name'], data['age'], data['gender'], data['phone'],
         data['address'], data['blood_type'], datetime.now().strftime('%Y-%m-%d'))
    )
    conn.commit()
    conn.close()


def update_patient(patient_id, data):
    conn = get_db()
    conn.execute(
        "UPDATE patients SET name=?, age=?, gender=?, phone=?, address=?, blood_type=? WHERE id=?",
        (data['name'], data['age'], data['gender'], data['phone'],
         data['address'], data['blood_type'], patient_id)
    )
    conn.commit()
    conn.close()


def delete_patient(patient_id):
    conn = get_db()
    conn.execute("DELETE FROM patients WHERE id=?", (patient_id,))
    conn.commit()
    conn.close()


# ── Staff CRUD ────────────────────────────────────────────────────────────────

def get_all_staff(search=None, role=None):
    conn = get_db()
    query = "SELECT * FROM staff WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE ? OR specialization LIKE ?)"
        params += [f'%{search}%', f'%{search}%']
    if role:
        query += " AND role=?"
        params.append(role)
    query += " ORDER BY name"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_staff_member(staff_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM staff WHERE id=?", (staff_id,)).fetchone()
    conn.close()
    return row


def get_doctors():
    conn = get_db()
    rows = conn.execute("SELECT * FROM staff WHERE role='Doctor' ORDER BY name").fetchall()
    conn.close()
    return rows


def create_staff(data):
    conn = get_db()
    conn.execute(
        "INSERT INTO staff (name, role, specialization, phone, email) VALUES (?,?,?,?,?)",
        (data['name'], data['role'], data['specialization'], data['phone'], data['email'])
    )
    conn.commit()
    conn.close()


def update_staff(staff_id, data):
    conn = get_db()
    conn.execute(
        "UPDATE staff SET name=?, role=?, specialization=?, phone=?, email=? WHERE id=?",
        (data['name'], data['role'], data['specialization'], data['phone'], data['email'], staff_id)
    )
    conn.commit()
    conn.close()


def delete_staff(staff_id):
    conn = get_db()
    conn.execute("DELETE FROM staff WHERE id=?", (staff_id,))
    conn.commit()
    conn.close()


# ── Appointment CRUD ──────────────────────────────────────────────────────────

def get_all_appointments(search=None, status=None, date_filter=None):
    conn = get_db()
    query = """
        SELECT a.*, p.name AS patient_name, s.name AS staff_name, s.specialization
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN staff s ON a.staff_id = s.id
        WHERE 1=1
    """
    params = []
    if search:
        query += " AND (p.name LIKE ? OR s.name LIKE ?)"
        params += [f'%{search}%', f'%{search}%']
    if status:
        query += " AND a.status=?"
        params.append(status)
    if date_filter:
        query += " AND a.date=?"
        params.append(date_filter)
    query += " ORDER BY a.date DESC, a.time"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_appointment(appt_id):
    conn = get_db()
    row = conn.execute("""
        SELECT a.*, p.name AS patient_name, s.name AS staff_name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN staff s ON a.staff_id = s.id
        WHERE a.id=?
    """, (appt_id,)).fetchone()
    conn.close()
    return row


def check_appointment_conflict(staff_id, date, time, exclude_id=None):
    conn = get_db()
    query = "SELECT id FROM appointments WHERE staff_id=? AND date=? AND time=? AND status!='Cancelled'"
    params = [staff_id, date, time]
    if exclude_id:
        query += " AND id!=?"
        params.append(exclude_id)
    row = conn.execute(query, params).fetchone()
    conn.close()
    return row is not None


def create_appointment(data):
    conn = get_db()
    conn.execute(
        "INSERT INTO appointments (patient_id, staff_id, date, time, status, notes) VALUES (?,?,?,?,?,?)",
        (data['patient_id'], data['staff_id'], data['date'], data['time'],
         data.get('status', 'Scheduled'), data.get('notes', ''))
    )
    conn.commit()
    conn.close()


def update_appointment(appt_id, data):
    conn = get_db()
    conn.execute(
        "UPDATE appointments SET patient_id=?, staff_id=?, date=?, time=?, status=?, notes=? WHERE id=?",
        (data['patient_id'], data['staff_id'], data['date'], data['time'],
         data['status'], data.get('notes', ''), appt_id)
    )
    conn.commit()
    conn.close()


def delete_appointment(appt_id):
    conn = get_db()
    conn.execute("DELETE FROM appointments WHERE id=?", (appt_id,))
    conn.commit()
    conn.close()


# ── Medical Records CRUD ──────────────────────────────────────────────────────

def get_all_records(search=None, patient_id=None):
    conn = get_db()
    query = """
        SELECT r.*, p.name AS patient_name, s.name AS staff_name
        FROM medical_records r
        JOIN patients p ON r.patient_id = p.id
        JOIN staff s ON r.staff_id = s.id
        WHERE 1=1
    """
    params = []
    if search:
        query += " AND (p.name LIKE ? OR r.diagnosis LIKE ?)"
        params += [f'%{search}%', f'%{search}%']
    if patient_id:
        query += " AND r.patient_id=?"
        params.append(patient_id)
    query += " ORDER BY r.date DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_record(record_id):
    conn = get_db()
    row = conn.execute("""
        SELECT r.*, p.name AS patient_name, s.name AS staff_name
        FROM medical_records r
        JOIN patients p ON r.patient_id = p.id
        JOIN staff s ON r.staff_id = s.id
        WHERE r.id=?
    """, (record_id,)).fetchone()
    conn.close()
    return row


def create_record(data):
    conn = get_db()
    conn.execute(
        "INSERT INTO medical_records (patient_id, staff_id, diagnosis, treatment, prescription, date) VALUES (?,?,?,?,?,?)",
        (data['patient_id'], data['staff_id'], data['diagnosis'], data['treatment'],
         data.get('prescription', ''), datetime.now().strftime('%Y-%m-%d'))
    )
    conn.commit()
    conn.close()


def update_record(record_id, data):
    conn = get_db()
    conn.execute(
        "UPDATE medical_records SET patient_id=?, staff_id=?, diagnosis=?, treatment=?, prescription=? WHERE id=?",
        (data['patient_id'], data['staff_id'], data['diagnosis'], data['treatment'],
         data.get('prescription', ''), record_id)
    )
    conn.commit()
    conn.close()


def delete_record(record_id):
    conn = get_db()
    conn.execute("DELETE FROM medical_records WHERE id=?", (record_id,))
    conn.commit()
    conn.close()


# ── Dashboard Stats ───────────────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_db()
    stats = {}
    stats['total_patients'] = conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
    stats['total_staff'] = conn.execute("SELECT COUNT(*) FROM staff").fetchone()[0]
    stats['total_doctors'] = conn.execute("SELECT COUNT(*) FROM staff WHERE role='Doctor'").fetchone()[0]
    stats['today_appointments'] = conn.execute(
        "SELECT COUNT(*) FROM appointments WHERE date=? AND status='Scheduled'",
        (datetime.now().strftime('%Y-%m-%d'),)
    ).fetchone()[0]
    stats['total_appointments'] = conn.execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
    stats['total_records'] = conn.execute("SELECT COUNT(*) FROM medical_records").fetchone()[0]
    stats['recent_patients'] = conn.execute(
        "SELECT * FROM patients ORDER BY created_date DESC LIMIT 5"
    ).fetchall()
    stats['upcoming_appointments'] = conn.execute("""
        SELECT a.*, p.name AS patient_name, s.name AS staff_name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN staff s ON a.staff_id = s.id
        WHERE a.date >= ? AND a.status='Scheduled'
        ORDER BY a.date, a.time LIMIT 5
    """, (datetime.now().strftime('%Y-%m-%d'),)).fetchall()
    conn.close()
    return stats
