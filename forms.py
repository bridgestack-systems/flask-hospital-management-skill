from flask_wtf import FlaskForm
from wtforms import (StringField, IntegerField, SelectField, TextAreaField,
                     DateField, TimeField, EmailField, SubmitField)
from wtforms.validators import DataRequired, Length, NumberRange, Email, Optional


class PatientForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    age = IntegerField('Age', validators=[DataRequired(), NumberRange(min=0, max=150)])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')],
                         validators=[DataRequired()])
    phone = StringField('Phone', validators=[DataRequired(), Length(min=7, max=20)])
    address = TextAreaField('Address', validators=[Optional(), Length(max=300)])
    blood_type = SelectField('Blood Type', choices=[
        ('', 'Unknown'),
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ], validators=[Optional()])
    submit = SubmitField('Save Patient')


class StaffForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    role = SelectField('Role', choices=[('Doctor', 'Doctor'), ('Nurse', 'Nurse'),
                                        ('Technician', 'Technician'), ('Admin', 'Admin')],
                       validators=[DataRequired()])
    specialization = StringField('Specialization / Department',
                                 validators=[Optional(), Length(max=100)])
    phone = StringField('Phone', validators=[DataRequired(), Length(min=7, max=20)])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Save Staff')


class AppointmentForm(FlaskForm):
    patient_id = SelectField('Patient', coerce=int, validators=[DataRequired()])
    staff_id = SelectField('Doctor / Staff', coerce=int, validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()])
    time = SelectField('Time', choices=[
        ('08:00', '08:00 AM'), ('08:30', '08:30 AM'),
        ('09:00', '09:00 AM'), ('09:30', '09:30 AM'),
        ('10:00', '10:00 AM'), ('10:30', '10:30 AM'),
        ('11:00', '11:00 AM'), ('11:30', '11:30 AM'),
        ('12:00', '12:00 PM'), ('12:30', '12:30 PM'),
        ('13:00', '01:00 PM'), ('13:30', '01:30 PM'),
        ('14:00', '02:00 PM'), ('14:30', '02:30 PM'),
        ('15:00', '03:00 PM'), ('15:30', '03:30 PM'),
        ('16:00', '04:00 PM'), ('16:30', '04:30 PM'),
        ('17:00', '05:00 PM'),
    ], validators=[DataRequired()])
    status = SelectField('Status', choices=[
        ('Scheduled', 'Scheduled'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
        ('No-Show', 'No-Show'),
    ], validators=[DataRequired()])
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Save Appointment')


class MedicalRecordForm(FlaskForm):
    patient_id = SelectField('Patient', coerce=int, validators=[DataRequired()])
    staff_id = SelectField('Attending Doctor', coerce=int, validators=[DataRequired()])
    diagnosis = TextAreaField('Diagnosis', validators=[DataRequired(), Length(min=3, max=500)])
    treatment = TextAreaField('Treatment Plan', validators=[DataRequired(), Length(min=3, max=1000)])
    prescription = TextAreaField('Prescription', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Save Record')
