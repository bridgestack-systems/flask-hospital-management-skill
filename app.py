import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_wtf.csrf import CSRFProtect
from models import (
    init_db, seed_sample_data,
    get_all_patients, get_patient, create_patient, update_patient, delete_patient,
    get_all_staff, get_staff_member, get_doctors, create_staff, update_staff, delete_staff,
    get_all_appointments, get_appointment, check_appointment_conflict,
    create_appointment, update_appointment, delete_appointment,
    get_all_records, get_record, create_record, update_record, delete_record,
    get_dashboard_stats,
)
from forms import PatientForm, StaffForm, AppointmentForm, MedicalRecordForm

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'hospital-mgmt-dev-secret-2024')
csrf = CSRFProtect(app)

# ── Init DB on startup ────────────────────────────────────────────────────────

with app.app_context():
    init_db()
    seed_sample_data()


# ── Dashboard ─────────────────────────────────────────────────────────────────

@app.route('/')
def dashboard():
    stats = get_dashboard_stats()
    return render_template('dashboard.html', stats=stats)


# ── Patients ──────────────────────────────────────────────────────────────────

@app.route('/patients')
def patients():
    search = request.args.get('search', '').strip()
    patients_list = get_all_patients(search or None)
    return render_template('patients/list.html', patients=patients_list, search=search)


@app.route('/patients/new', methods=['GET', 'POST'])
def new_patient():
    form = PatientForm()
    if form.validate_on_submit():
        create_patient({
            'name': form.name.data,
            'age': form.age.data,
            'gender': form.gender.data,
            'phone': form.phone.data,
            'address': form.address.data or '',
            'blood_type': form.blood_type.data or '',
        })
        flash('Patient registered successfully.', 'success')
        return redirect(url_for('patients'))
    return render_template('patients/form.html', form=form, title='Register Patient')


@app.route('/patients/<int:patient_id>')
def view_patient(patient_id):
    patient = get_patient(patient_id)
    if not patient:
        flash('Patient not found.', 'danger')
        return redirect(url_for('patients'))
    appts = [a for a in get_all_appointments() if a['patient_id'] == patient_id]
    records = get_all_records(patient_id=patient_id)
    return render_template('patients/view.html', patient=patient, appointments=appts, records=records)


@app.route('/patients/<int:patient_id>/edit', methods=['GET', 'POST'])
def edit_patient(patient_id):
    patient = get_patient(patient_id)
    if not patient:
        flash('Patient not found.', 'danger')
        return redirect(url_for('patients'))
    form = PatientForm(data=dict(patient))
    if form.validate_on_submit():
        update_patient(patient_id, {
            'name': form.name.data,
            'age': form.age.data,
            'gender': form.gender.data,
            'phone': form.phone.data,
            'address': form.address.data or '',
            'blood_type': form.blood_type.data or '',
        })
        flash('Patient updated successfully.', 'success')
        return redirect(url_for('view_patient', patient_id=patient_id))
    return render_template('patients/form.html', form=form, title='Edit Patient', patient=patient)


@app.route('/patients/<int:patient_id>/delete', methods=['POST'])
def del_patient(patient_id):
    delete_patient(patient_id)
    flash('Patient deleted.', 'info')
    return redirect(url_for('patients'))


# ── Staff ─────────────────────────────────────────────────────────────────────

@app.route('/staff')
def staff():
    search = request.args.get('search', '').strip()
    role = request.args.get('role', '').strip()
    staff_list = get_all_staff(search or None, role or None)
    return render_template('staff/list.html', staff=staff_list, search=search, role=role)


@app.route('/staff/new', methods=['GET', 'POST'])
def new_staff():
    form = StaffForm()
    if form.validate_on_submit():
        try:
            create_staff({
                'name': form.name.data,
                'role': form.role.data,
                'specialization': form.specialization.data or '',
                'phone': form.phone.data,
                'email': form.email.data,
            })
            flash('Staff member added successfully.', 'success')
            return redirect(url_for('staff'))
        except Exception:
            flash('Email already exists. Please use a different email.', 'danger')
    return render_template('staff/form.html', form=form, title='Add Staff Member')


@app.route('/staff/<int:staff_id>/edit', methods=['GET', 'POST'])
def edit_staff(staff_id):
    member = get_staff_member(staff_id)
    if not member:
        flash('Staff member not found.', 'danger')
        return redirect(url_for('staff'))
    form = StaffForm(data=dict(member))
    if form.validate_on_submit():
        try:
            update_staff(staff_id, {
                'name': form.name.data,
                'role': form.role.data,
                'specialization': form.specialization.data or '',
                'phone': form.phone.data,
                'email': form.email.data,
            })
            flash('Staff member updated successfully.', 'success')
            return redirect(url_for('staff'))
        except Exception:
            flash('Email already in use by another staff member.', 'danger')
    return render_template('staff/form.html', form=form, title='Edit Staff Member', member=member)


@app.route('/staff/<int:staff_id>/delete', methods=['POST'])
def del_staff(staff_id):
    delete_staff(staff_id)
    flash('Staff member removed.', 'info')
    return redirect(url_for('staff'))


# ── Appointments ──────────────────────────────────────────────────────────────

@app.route('/appointments')
def appointments():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    date_filter = request.args.get('date', '').strip()
    appts = get_all_appointments(search or None, status or None, date_filter or None)
    return render_template('appointments/list.html', appointments=appts,
                           search=search, status=status, date_filter=date_filter)


@app.route('/appointments/new', methods=['GET', 'POST'])
def new_appointment():
    form = AppointmentForm()
    patients_list = get_all_patients()
    staff_list = get_all_staff()
    form.patient_id.choices = [(p['id'], p['name']) for p in patients_list]
    form.staff_id.choices = [(s['id'], f"{s['name']} ({s['role']})") for s in staff_list]

    # Pre-fill patient if coming from patient view
    preselect_patient = request.args.get('patient_id', type=int)
    if preselect_patient and request.method == 'GET':
        form.patient_id.data = preselect_patient

    if form.validate_on_submit():
        date_str = form.date.data.strftime('%Y-%m-%d')
        if check_appointment_conflict(form.staff_id.data, date_str, form.time.data):
            flash('That time slot is already booked for this staff member. Please choose another.', 'warning')
        else:
            create_appointment({
                'patient_id': form.patient_id.data,
                'staff_id': form.staff_id.data,
                'date': date_str,
                'time': form.time.data,
                'status': form.status.data,
                'notes': form.notes.data or '',
            })
            flash('Appointment scheduled successfully.', 'success')
            return redirect(url_for('appointments'))
    return render_template('appointments/form.html', form=form, title='New Appointment')


@app.route('/appointments/<int:appt_id>/edit', methods=['GET', 'POST'])
def edit_appointment(appt_id):
    appt = get_appointment(appt_id)
    if not appt:
        flash('Appointment not found.', 'danger')
        return redirect(url_for('appointments'))

    patients_list = get_all_patients()
    staff_list = get_all_staff()

    form = AppointmentForm(data=dict(appt))
    form.patient_id.choices = [(p['id'], p['name']) for p in patients_list]
    form.staff_id.choices = [(s['id'], f"{s['name']} ({s['role']})") for s in staff_list]

    if form.validate_on_submit():
        date_str = form.date.data.strftime('%Y-%m-%d')
        if check_appointment_conflict(form.staff_id.data, date_str, form.time.data, exclude_id=appt_id):
            flash('That time slot is already booked. Please choose another.', 'warning')
        else:
            update_appointment(appt_id, {
                'patient_id': form.patient_id.data,
                'staff_id': form.staff_id.data,
                'date': date_str,
                'time': form.time.data,
                'status': form.status.data,
                'notes': form.notes.data or '',
            })
            flash('Appointment updated.', 'success')
            return redirect(url_for('appointments'))
    return render_template('appointments/form.html', form=form, title='Edit Appointment', appt=appt)


@app.route('/appointments/<int:appt_id>/delete', methods=['POST'])
def del_appointment(appt_id):
    delete_appointment(appt_id)
    flash('Appointment removed.', 'info')
    return redirect(url_for('appointments'))


# ── Medical Records ───────────────────────────────────────────────────────────

@app.route('/records')
def records():
    search = request.args.get('search', '').strip()
    records_list = get_all_records(search or None)
    return render_template('records/list.html', records=records_list, search=search)


@app.route('/records/new', methods=['GET', 'POST'])
def new_record():
    form = MedicalRecordForm()
    patients_list = get_all_patients()
    doctors_list = get_doctors()
    form.patient_id.choices = [(p['id'], p['name']) for p in patients_list]
    form.staff_id.choices = [(s['id'], f"{s['name']} - {s['specialization']}") for s in doctors_list]

    preselect_patient = request.args.get('patient_id', type=int)
    if preselect_patient and request.method == 'GET':
        form.patient_id.data = preselect_patient

    if form.validate_on_submit():
        create_record({
            'patient_id': form.patient_id.data,
            'staff_id': form.staff_id.data,
            'diagnosis': form.diagnosis.data,
            'treatment': form.treatment.data,
            'prescription': form.prescription.data or '',
        })
        flash('Medical record created.', 'success')
        return redirect(url_for('records'))
    return render_template('records/form.html', form=form, title='New Medical Record')


@app.route('/records/<int:record_id>')
def view_record(record_id):
    record = get_record(record_id)
    if not record:
        flash('Record not found.', 'danger')
        return redirect(url_for('records'))
    return render_template('records/view.html', record=record)


@app.route('/records/<int:record_id>/edit', methods=['GET', 'POST'])
def edit_record(record_id):
    record = get_record(record_id)
    if not record:
        flash('Record not found.', 'danger')
        return redirect(url_for('records'))

    patients_list = get_all_patients()
    doctors_list = get_doctors()

    form = MedicalRecordForm(data=dict(record))
    form.patient_id.choices = [(p['id'], p['name']) for p in patients_list]
    form.staff_id.choices = [(s['id'], f"{s['name']} - {s['specialization']}") for s in doctors_list]

    if form.validate_on_submit():
        update_record(record_id, {
            'patient_id': form.patient_id.data,
            'staff_id': form.staff_id.data,
            'diagnosis': form.diagnosis.data,
            'treatment': form.treatment.data,
            'prescription': form.prescription.data or '',
        })
        flash('Medical record updated.', 'success')
        return redirect(url_for('view_record', record_id=record_id))
    return render_template('records/form.html', form=form, title='Edit Medical Record', record=record)


@app.route('/records/<int:record_id>/delete', methods=['POST'])
def del_record(record_id):
    delete_record(record_id)
    flash('Medical record deleted.', 'info')
    return redirect(url_for('records'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
