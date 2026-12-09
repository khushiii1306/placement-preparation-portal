
import secrets
import hashlib
import os
import json
import urllib.request
import urllib.error

from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify


def create_email_verification_blueprint(db, EmailOTP, mail):

    email_bp = Blueprint("email_verification", __name__)

    # SEND OTP API
    @email_bp.route("/api/email/send-otp", methods=["POST"])
    def send_otp():

        data = request.get_json() or {}
        email = data.get("email", "").strip().lower()

        if not email:
            return jsonify({"message": "Email is required"}), 400

        api_key = os.getenv("RESEND_API_KEY")

        if not api_key:
            return jsonify({"message": "Email service is not configured"}), 500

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

            payload = {
                "from": "Placement Preparation Portal <onboarding@resend.dev>",
                "to": [email],
                "subject": "Placement Portal - Email Verification OTP",
                "html": f"""
                    <h2>Placement Preparation Portal</h2>
                    <p>Hello,</p>
                    <p>Your email verification OTP is:</p>
                    <h1>{otp}</h1>
                    <p>This OTP is valid for 5 minutes.</p>
                    <p>Please do not share this OTP with anyone.</p>
                    <p>Regards,<br>Placement Preparation Portal Team</p>
                """
            }

            req = urllib.request.Request(
                "https://api.resend.com/emails",
                data=json.dumps(payload).encode("utf-8"),
                headers={
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "PlacementPreparationPortal/1.0"
},
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=20) as response:
                response.read()

            return jsonify({
                "message": "OTP sent successfully"
            }), 200

        except urllib.error.HTTPError as error:
            print("Resend API error:", error.read().decode("utf-8", errors="replace"))
            return jsonify({
                "message": "Unable to send OTP. Please try again."
            }), 500

        except Exception as error:
            print("OTP sending error:", str(error))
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
