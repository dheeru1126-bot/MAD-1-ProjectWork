# routes/doctor_routes.py
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from datetime import datetime

from Models import db
from Models.Models import Appointment, Treatment

doctor_bp = Blueprint('doctor', __name__, template_folder='../templates')

# ------------------ Doctor Dashboard ------------------
@doctor_bp.route('/doctor/dashboard')
@login_required
def dashboard():
    if getattr(current_user, "role", None) != "doctor":
        return "Unauthorized", 403

    # Today's date
    today = datetime.today().date()

    # Appointments for today or upcoming
    upcoming = Appointment.query.filter(
        Appointment.doctor_id == current_user.id,
        Appointment.date >= today
    ).order_by(Appointment.date.asc(), Appointment.time.asc()).all()

    return render_template("doctor_dashboard.html", appointments=upcoming)

# ------------------ Update Appointment Status ------------------
@doctor_bp.route('/doctor/update_status/<int:appointment_id>', methods=['POST'])
@login_required
def update_status(appointment_id):
    if getattr(current_user, "role", None) != "doctor":
        return "Unauthorized", 403

    status = request.form.get("status", "").strip()
    if not status:
        flash("No status provided.", "warning")
        return redirect(url_for('doctor.dashboard'))

    appointment = Appointment.query.get_or_404(appointment_id)

    # ensure this doctor owns the appointment
    if appointment.doctor_id != current_user.id:
        return "Unauthorized", 403

    appointment.status = status
    db.session.commit()

    flash("Appointment status updated!", "success")
    return redirect(url_for('doctor.dashboard'))

# ------------------ Add Treatment ------------------
@doctor_bp.route('/doctor/treatment/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def add_treatment(appointment_id):
    if getattr(current_user, "role", None) != "doctor":
        return "Unauthorized", 403

    appointment = Appointment.query.get_or_404(appointment_id)

    # ensure this doctor owns the appointment
    if appointment.doctor_id != current_user.id:
        return "Unauthorized", 403

    if request.method == "POST":
        diagnosis = request.form.get("diagnosis", "").strip()
        prescription = request.form.get("prescription", "").strip()
        notes = request.form.get("notes", "").strip()

        treatment = Treatment(
            appointment_id=appointment_id,
            diagnosis=diagnosis or None,
            prescription=prescription or None,
            notes=notes or None
        )
        db.session.add(treatment)

        # set status = Completed
        appointment.status = "Completed"
        db.session.commit()

        flash("Treatment saved!", "success")
        return redirect(url_for('doctor.dashboard'))

    return render_template("add_treatment.html", appointment=appointment)
