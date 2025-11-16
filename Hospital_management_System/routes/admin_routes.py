from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user

from Models import db
from Models.Models import Doctor, Patient, Appointment

admin_bp = Blueprint('admin', __name__, template_folder='../templates')

# Admin dashboard
@admin_bp.route('/admin/dashboard')
@login_required
def dashboard():
    if getattr(current_user, "role", None) != 'admin':
        return "Unauthorized", 403

    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()

    return render_template('admin_dashboard.html',
                           total_doctors=total_doctors,
                           total_patients=total_patients,
                           total_appointments=total_appointments)

# Add doctor
@admin_bp.route('/admin/add_doctor', methods=['GET', 'POST'])
@login_required
def add_doctor():
    if getattr(current_user, "role", None) != 'admin':
        return "Unauthorized", 403

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        specialization = request.form.get('specialization', '').strip()
        password = request.form.get('password', '')

        if not (name and email and specialization and password):
            flash("Please fill all required fields.", "warning")
            return redirect(url_for('admin.add_doctor'))

        if Doctor.query.filter_by(email=email).first():
            flash("Doctor with that email already exists!", "danger")
            return redirect(url_for('admin.add_doctor'))

        doctor = Doctor(name=name, email=email, specialization=specialization)
        doctor.set_password(password)
        db.session.add(doctor)
        db.session.commit()

        flash("Doctor added successfully!", "success")
        return redirect(url_for('admin.dashboard'))

    return render_template('add_doctor.html')

# View appointments
@admin_bp.route('/admin/appointments')
@login_required
def view_appointments():
    if getattr(current_user, "role", None) != 'admin':
        return "Unauthorized", 403

    appointments = Appointment.query.order_by(Appointment.date, Appointment.time).all()
    return render_template('view_appointments.html', appointments=appointments)
