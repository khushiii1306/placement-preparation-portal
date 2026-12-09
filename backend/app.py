
import os
from functools import wraps
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import URL
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from flask_mail import Mail, Message
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from sqlalchemy.exc import IntegrityError

load_dotenv()

app = Flask(__name__)


CORS(app, origins=[
    "https://placement-preparation-portal-kappa.vercel.app",
    "https://placement-preparation-portal-p1uzt5k9y-placement-portal4.vercel.app",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
])


app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER")
app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", 587))
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_USERNAME")

mail = Mail(app)

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600
app.config["JWT_DECODE_ALGORITHMS"] = ["HS256"]

jwt = JWTManager(app)

db_url = URL.create(
    "postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url

db = SQLAlchemy(app)


# USER MODEL
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="STUDENT")
    created_at = db.Column(db.DateTime, server_default=db.func.now())


# COLLEGE MODEL
class College(db.Model):
    __tablename__ = "colleges"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    college_name = db.Column(db.String(200), nullable=False)
    official_email = db.Column(db.String(150), unique=True, nullable=False)
    email_domain = db.Column(db.String(100), nullable=False)
    college_code = db.Column(db.String(50), unique=True, nullable=False)

    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100), nullable=False)

    website = db.Column(db.String(255))
    placement_officer_name = db.Column(db.String(150))
    placement_officer_contact = db.Column(db.String(20))

    status = db.Column(
        db.String(20),
        nullable=False,
        default="PENDING"
    )

    created_at = db.Column(db.DateTime, server_default=db.func.now())


# ROLE-BASED AUTHORIZATION
def role_required(*allowed_roles):
    def decorator(fn):

        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):

            user_id = get_jwt_identity()
            user = db.session.get(User, int(user_id))

            if not user:
                return jsonify({
                    "message": "User not found"
                }), 404

            if user.role not in allowed_roles:
                return jsonify({
                    "message": "Access forbidden"
                }), 403

            return fn(*args, **kwargs)

        return wrapper

    return decorator



# STUDENT REGISTRATION
@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json() or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "message": "Name, email and password are required"
        }), 400

    # CHECK EMAIL OTP VERIFICATION
    otp_record = EmailOTP.query.filter_by(email=email).first()

    if not otp_record or not otp_record.is_verified:
        return jsonify({
            "message": "Please verify your email before registration"
        }), 403

    # CHECK OTP EXPIRY
    if otp_record.expires_at < datetime.utcnow():
        return jsonify({
            "message": "OTP has expired. Please verify your email again."
        }), 403

    # CHECK EXISTING USER
    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "message": "Email already registered"
        }), 409

    try:
        user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role="STUDENT"
        )

        db.session.add(user)
        db.session.delete(otp_record)
        db.session.commit()

        return jsonify({
            "message": "Registration successful",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
        }), 201

    except Exception:
        db.session.rollback()

        return jsonify({
            "message": "Registration failed. Please try again."
        }), 500


# COLLEGE REGISTRATION API
@app.route("/api/college/register", methods=["POST"])
def college_register():

    data = request.get_json() or {}

    college_name = data.get("college_name", "").strip()
    official_email = data.get("official_email", "").strip().lower()
    password = data.get("password", "")
    college_code = data.get("college_code", "").strip().upper()

    city = data.get("city", "").strip()
    state = data.get("state", "").strip()
    country = data.get("country", "").strip()

    website = data.get("website", "").strip()
    officer_name = data.get("placement_officer_name", "").strip()
    officer_contact = data.get("placement_officer_contact", "").strip()

    # CHECK REQUIRED FIELDS
    if not all([
        college_name,
        official_email,
        password,
        college_code,
        city,
        state,
        country
    ]):
        return jsonify({
            "message": "Please fill all required fields"
        }), 400

    # VALIDATE INPUT
    if len(college_name) > 100:
        return jsonify({
            "message": "College name must not exceed 100 characters"
        }), 400

    if "@" not in official_email or official_email.startswith("@"):
        return jsonify({
            "message": "Please enter a valid email"
        }), 400

    if len(password) < 8:
        return jsonify({
            "message": "Password must be at least 8 characters"
        }), 400

    # CHECK EXISTING EMAIL
    existing_user = User.query.filter_by(
        email=official_email
    ).first()

    if existing_user:
        return jsonify({
            "message": "Email already registered"
        }), 409

    existing_college = College.query.filter_by(
        college_code=college_code
    ).first()

    if existing_college:
        return jsonify({
            "message": "College code already registered"
        }), 409

    try:
        # CREATE COLLEGE USER ACCOUNT
        user = User(
            name=college_name,
            email=official_email,
            password_hash=generate_password_hash(password),
            role="COLLEGE"
        )

        db.session.add(user)
        db.session.flush()

        # CREATE COLLEGE PROFILE
        college = College(
            user_id=user.id,
            college_name=college_name,
            official_email=official_email,
            email_domain=official_email.rsplit("@", 1)[1],
            college_code=college_code,
            city=city,
            state=state,
            country=country,
            website=website or None,
            placement_officer_name=officer_name or None,
            placement_officer_contact=officer_contact or None,
            status="PENDING"
        )

        db.session.add(college)

        # DELETE USED OTP AFTER SUCCESSFUL REGISTRATION
        db.session.delete(otp_record)

        db.session.commit()

        return jsonify({
            "message": "College registration submitted successfully. Waiting for admin approval.",
            "college": {
                "id": college.id,
                "college_name": college.college_name,
                "email": college.official_email,
                "college_code": college.college_code,
                "status": college.status
            }
        }), 201

    except IntegrityError:
        db.session.rollback()

        return jsonify({
            "message": "Email or college code already exists"
        }), 409

    except Exception:
        db.session.rollback()

        return jsonify({
            "message": "Registration failed due to a server error"
        }), 500


# USER LOGIN
@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json() or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "message": "Email and password are required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "message": "Invalid email or password"
        }), 401

    # CHECK COLLEGE APPROVAL STATUS
    if user.role == "COLLEGE":

        college = College.query.filter_by(
            user_id=user.id
        ).first()

        if not college:
            return jsonify({
                "message": "College profile not found"
            }), 404

        if college.status != "APPROVED":
            return jsonify({
                "message": f"College account is {college.status}. Please wait for admin approval."
            }), 403

    # GENERATE TOKEN FOR VALID USERS
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "role": user.role,
            "email": user.email
        }
    )

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }), 200


# STUDENT PROFILE
@app.route("/api/profile", methods=["GET"])
@jwt_required()
def profile():

    user_id = get_jwt_identity()

    user = db.session.get(User, int(user_id))

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    }), 200


# ADMIN DASHBOARD - ADMIN ONLY
@app.route("/api/admin/dashboard", methods=["GET"])
@role_required("ADMIN")
def admin_dashboard():

    return jsonify({
        "message": "Welcome to Admin Dashboard",
        "access": "Admin access granted"
    }), 200


# ADMIN - VIEW PENDING COLLEGES
@app.route("/api/admin/colleges/pending", methods=["GET"])
@role_required("ADMIN")
def get_pending_colleges():

    pending_colleges = College.query.filter_by(
        status="PENDING"
    ).all()

    colleges = []

    for college in pending_colleges:
        colleges.append({
            "id": college.id,
            "college_name": college.college_name,
            "official_email": college.official_email,
            "college_code": college.college_code,
            "city": college.city,
            "state": college.state,
            "status": college.status
        })

    return jsonify({
        "total_pending": len(colleges),
        "colleges": colleges
    }), 200


# ADMIN - APPROVE OR REJECT COLLEGE
@app.route("/api/admin/colleges/<int:college_id>/status", methods=["PATCH"])
@role_required("ADMIN")
def update_college_status(college_id):

    data = request.get_json()

    if not data or "status" not in data:
        return jsonify({
            "message": "Status is required"
        }), 400

    new_status = data["status"].upper()

    if new_status not in ["APPROVED", "REJECTED"]:
        return jsonify({
            "message": "Status must be APPROVED or REJECTED"
        }), 400

    college = db.session.get(College, college_id)

    if not college:
        return jsonify({
            "message": "College not found"
        }), 404

    if college.status != "PENDING":
        return jsonify({
            "message": "Only pending colleges can be updated"
        }), 400

    college.status = new_status
    db.session.commit()

    return jsonify({
        "message": f"College {new_status.lower()} successfully",
        "college_id": college.id,
        "college_name": college.college_name,
        "status": college.status
    }), 200


# COLLEGE DASHBOARD - COLLEGE ONLY
@app.route("/api/college/dashboard", methods=["GET"])
@role_required("COLLEGE")
def college_dashboard():

    return jsonify({
        "message": "Welcome to College Dashboard",
        "access": "College access granted"
    }), 200


# DATABASE CONNECTION TEST
@app.route("/db-test")
def db_test():

    try:
        db.session.execute(db.text("SELECT 1"))
        return "PostgreSQL connected successfully!"

    except Exception:
        return "Database connection failed", 500


# HOME ROUTE
@app.route("/")
def home():

    return "Placement Preparation Portal Backend is running!"


# CREATE INITIAL ADMIN ACCOUNT
def create_admin_account():

    admin_email = "khushiii1306@gmail.com"

    existing_admin = User.query.filter_by(
        email=admin_email
    ).first()

    if existing_admin:
        print("Admin account already exists!")
        return

    admin = User(
        name="Khushi",
        email=admin_email,
        password_hash=generate_password_hash(
            os.environ["ADMIN_PASSWORD"]
        ),
        role="ADMIN"
    )

    db.session.add(admin)
    db.session.commit()

    print("Admin account created successfully!")


# STUDENT DASHBOARD MODEL
from student_dashboard.models import create_student_performance_model

StudentPerformance = create_student_performance_model(db, User)


# COMPANIES AND JOBS MODELS
from companies_jobs.models import create_company_model, create_job_model

Company = create_company_model(db)
Job = create_job_model(db, Company)


# EMAIL VERIFICATION MODEL AND BLUEPRINT
from email_verification.otp_models import create_email_otp_model

EmailOTP = create_email_otp_model(db)

from email_verification.routes import create_email_verification_blueprint

email_verification_bp = create_email_verification_blueprint(
    db, EmailOTP, mail
)

app.register_blueprint(email_verification_bp)


# MOCK TEST AND RESULTS BLUEPRINTS
from mock_test import mock_test_bp
from results import results_bp

app.register_blueprint(mock_test_bp)
app.register_blueprint(results_bp)


# CREATE DATABASE TABLES
with app.app_context():
    db.create_all()
    create_admin_account()


# STUDENT DASHBOARD ROUTES
from student_dashboard.routes import register_student_dashboard_routes

register_student_dashboard_routes(app, db, User, role_required)


if __name__ == "__main__":
    app.run(debug=False)
