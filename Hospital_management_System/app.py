import os
import argparse
from flask import Flask, session, render_template
from flask_login import LoginManager, login_required, current_user
from config import Config

from Models import db

login_manager = LoginManager()
login_manager.login_view = 'auth.login'


def create_app():
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # init extensions
    db.init_app(app)
    login_manager.init_app(app)

        # Register blueprints AFTER db.init_app to avoid import-time DB use
    from routes.main import main_bp
    from routes.auth_routes import auth_bp
    from routes.admin_routes import admin_bp
    from routes.doctor_routes import doctor_bp
    from routes.patient_routes import patient_bp

    app.register_blueprint(main_bp)   # register main first (it provides "/")
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(patient_bp)


    # Home route
    @app.route('/')
    def home():
        return render_template("home.html")

    # ==============================
    # DEBUG ROUTE (KEEP TEMPORARILY)
    # ==============================
    @app.route('/whoami')
    @login_required
    def whoami():
        return f"ID: {current_user.get_id()}, Role: {current_user.role}"
    # ==============================

    return app


# ==============================
# USER LOADER (imports models lazily)
# ==============================
@login_manager.user_loader
def load_user(user_id):
    """
    Load user by id. We read the role from session so we know which model
    class to query (Admin/Doctor/Patient). Models are imported lazily to
    avoid circular imports at module import time.
    """
    role = session.get("user_role")
    if not role:
        return None

    from Models.Models import Admin, Doctor, Patient

    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return None

    if role == "admin":
        return Admin.query.get(uid)
    elif role == "doctor":
        return Doctor.query.get(uid)
    elif role == "patient":
        return Patient.query.get(uid)

    return None
# ==============================


def setup_db(app, admin_username='admin', admin_password='admin123'):
    """Create tables and a default admin user."""
    from Models.Models import Admin  # import lazily to avoid cycles
    with app.app_context():
        db.create_all()
        if not Admin.query.filter_by(username=admin_username).first():
            admin = Admin(username=admin_username)
            admin.set_password(admin_password)
            db.session.add(admin)
            db.session.commit()
            print(f"Default admin created -> username:{admin_username}, password:{admin_password}")
        else:
            print("Admin already exists.")


# Entry point
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--init-db", action="store_true", help="Create DB and default admin")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=5000, type=int)
    args = parser.parse_args()

    app = create_app()

    if args.init_db:
        os.makedirs("instance", exist_ok=True)
        setup_db(app)
    else:
        # debug=True for development only
        app.run(host=args.host, port=args.port, debug=True)
