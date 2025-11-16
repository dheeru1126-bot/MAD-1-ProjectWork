from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from datetime import datetime

from Models import db
from Models.Models import Doctor, Appointment

patient_bp = Blueprint('patient', __name__, template_folder='../templates')

# Patient dashboard: show specializations and doctors (simple)
@patient_bp.route('/patient/dashboard')
@login_required
def dashboard():
    if getattr(current_user, "role", None) != 'patient':
        return "Unauthorized", 403

    # show list of doctors (simple): you can add filters later
    doctors = Doctor.query.all()
    upcoming = Appointment.query.filter_by(patient_id=current_user.id).order_by(Appointment.date.asc(), Appointment.time.asc()).all()
    return render_template('patient_dashboard.html', doctors=doctors, appointments=upcoming)

# Book appointment (GET shows form, POST creates)
@patient_bp.route('/patient/book/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
def book_appointment(doctor_id):
    if getattr(current_user, "role", None) != 'patient':
        return "Unauthorized", 403

    doctor = Doctor.query.get_or_404(doctor_id)

    if request.method == 'POST':
        date_str = request.form.get('date', '').strip()      # expected "YYYY-MM-DD"
        time_str = request.form.get('time', '').strip()      # expected "HH:MM"

        # parse to date/time objects
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            time_obj = datetime.strptime(time_str, "%H:%M").time()
        except (ValueError, TypeError):
            flash("Invalid date/time format. Use YYYY-MM-DD and HH:MM.", "danger")
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))

        # prevent double booking: same doctor, date, time with status Booked
        existing = Appointment.query.filter_by(
            doctor_id=doctor.id,
            date=date_obj,
            time=time_obj,
            status='Booked'
        ).first()

        if existing:
            flash("Selected slot is already booked. Choose another slot.", "warning")
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))

        # create appointment
        appt = Appointment(
            doctor_id=doctor.id,
            patient_id=current_user.id,
            date=date_obj,
            time=time_obj,
            status='Booked'
        )
        db.session.add(appt)
        db.session.commit()
        flash("Appointment booked successfully.", "success")
        return redirect(url_for('patient.dashboard'))

    # GET: show simple booking form
    return render_template('book_appointment.html', doctor=doctor)

# Cancel appointment
@patient_bp.route('/patient/cancel/<int:appointment_id>', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    if getattr(current_user, "role", None) != 'patient':
        return "Unauthorized", 403

    appt = Appointment.query.get_or_404(appointment_id)
    if appt.patient_id != current_user.id:
        return "Unauthorized", 403

    appt.status = 'Cancelled'
    db.session.commit()
    flash("Appointment cancelled.", "info")
    return redirect(url_for('patient.dashboard'))

# View appointment history (with treatments)
@patient_bp.route('/patient/history')
@login_required
def history():
    if getattr(current_user, "role", None) != 'patient':
        return "Unauthorized", 403

    appts = Appointment.query.filter_by(patient_id=current_user.id).order_by(Appointment.date.desc(), Appointment.time.desc()).all()
    return render_template('patient_history.html', appointments=appts)
