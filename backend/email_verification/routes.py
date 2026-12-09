
import secrets
import hashlib
from datetime import datetime, timedelta

from flask import Blueprint, request, jsonify
from flask_mail import Message


def create_email_verification_blueprint(db, EmailOTP, mail):

    email_bp = Blueprint("email_verification", __name__)

    # SEND OTP API
    @email_bp.route("/api/email/send-otp", methods=["POST"])
    def send_otp():

        data = request.get_json() or {}
        email = data.get("email", "").strip().lower()

        if not email:
            return jsonify({"message": "Email is required"}), 400

        otp = str(secrets.randbelow(900000) + 100000)
        otp_hash = hashlib.sha256(otp.encode()).hexdigest()

        try:
            existing_otp = EmailOTP.query.filter_by(email=email).first()

            if existing_otp:
                existing_otp.otp_hash = otp_hash
                existing_otp.expires_at = datetime.utcnow() + timedelta(minutes=5)
                existing_otp.is_verified = False
                existing_otp.attempts = 0
            else:
                new_otp = EmailOTP(
                    email=email,
                    otp_hash=otp_hash,
                    expires_at=datetime.utcnow() + timedelta(minutes=5),
                    is_verified=False,
                    attempts=0
                )
                db.session.add(new_otp)

            db.session.commit()

            message = Message(
                subject="Placement Portal - Email Verification OTP",
                recipients=[email],
                body=f"""
Hello,

Your OTP for Placement Preparation Portal email verification is: {otp}

This OTP is valid for 5 minutes.

Please do not share this OTP with anyone.

Regards,
Placement Preparation Portal Team
"""
            )

            mail.send(message)

            return jsonify({
                "message": "OTP sent successfully"
            }), 200

        except Exception:
            db.session.rollback()
            return jsonify({
                "message": "Unable to send OTP. Please try again."
            }), 500

    # VERIFY OTP API
    @email_bp.route("/api/email/verify-otp", methods=["POST"])
    def verify_otp():

        data = request.get_json() or {}

        email = data.get("email", "").strip().lower()
        otp = data.get("otp", "").strip()

        if not email or not otp:
            return jsonify({
                "message": "Email and OTP are required"
            }), 400

        record = EmailOTP.query.filter_by(email=email).first()

        if not record:
            return jsonify({
                "message": "Please request an OTP first"
            }), 404

        if record.is_verified:
            return jsonify({
                "message": "Email already verified"
            }), 200

        if record.expires_at < datetime.utcnow():
            return jsonify({
                "message": "OTP has expired. Please request a new OTP."
            }), 400

        if record.attempts >= 5:
            return jsonify({
                "message": "Too many attempts. Please request a new OTP."
            }), 429

        otp_hash = hashlib.sha256(otp.encode()).hexdigest()

        if otp_hash != record.otp_hash:
            record.attempts += 1
            db.session.commit()

            return jsonify({
                "message": "Invalid OTP"
            }), 400

        record.is_verified = True
        db.session.commit()

        return jsonify({
            "message": "Email verified successfully"
        }), 200

    return email_bp
