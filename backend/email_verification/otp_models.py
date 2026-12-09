
from datetime import datetime

def create_email_otp_model(db):

    class EmailOTP(db.Model):
        __tablename__ = "email_otps"

        id = db.Column(db.Integer, primary_key=True)

        email = db.Column(
            db.String(150),
            unique=True,
            nullable=False
        )

        otp_hash = db.Column(
            db.String(255),
            nullable=False
        )

        expires_at = db.Column(
            db.DateTime,
            nullable=False
        )

        is_verified = db.Column(
            db.Boolean,
            default=False,
            nullable=False
        )

        attempts = db.Column(
            db.Integer,
            default=0,
            nullable=False
        )

        created_at = db.Column(
            db.DateTime,
            default=datetime.utcnow,
            nullable=False
        )

        def __repr__(self):
            return f"<EmailOTP email={self.email}>"

    return EmailOTP
