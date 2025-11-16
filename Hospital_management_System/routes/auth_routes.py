from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required

from Models import db
from Models.Models import Admin, Doctor, Patient

auth_bp = Blueprint('auth', __name__, template_folder='../templates')

# ---------- Login ----------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        raw_email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', '').strip().lower()

        # normalize email/username
        email = raw_email.lower()

        user = None
        if role == 'admin':
            # Admin uses `username`
            user = Admin.query.filter_by(username=email).first()
        elif role == 'doctor':
            user = Doctor.query.filter_by(email=email).first()
        elif role == 'patient':
            user = Patient.query.filter_by(email=email).first()
        else:
            flash("Please select a valid role.", "warning")
            return redirect(url_for('auth.login'))

        if user and user.check_password(password):
            session['user_role'] = getattr(user, "role", role)
            login_user(user)
            flash(f"Logged in as {session['user_role']}.", "success")
            try:
                return redirect(url_for(f"{role}.dashboard"))
            except Exception:
                return redirect(url_for('auth.login'))
        else:
            flash("Invalid credentials", "danger")
            return redirect(url_for('auth.login'))

    return render_template('login.html')


# ---------- Logout ----------
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    session.pop('user_role', None)
    flash("Logged out successfully", "info")
    return redirect(url_for('auth.login'))


# ---------- Patient Registration ----------
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        contact = request.form.get('contact', '').strip()
        password = request.form.get('password', '')

        if not (name and email and password):
            flash("Please fill out name, email and password.", "warning")
            return redirect(url_for('auth.register'))

        if Patient.query.filter_by(email=email).first():
            flash("Email already registered!", "warning")
            return redirect(url_for('auth.register'))

        patient = Patient(name=name, email=email, contact=contact)
        patient.set_password(password)
        db.session.add(patient)
        db.session.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for('auth.login'))

    return render_template('register.html')
