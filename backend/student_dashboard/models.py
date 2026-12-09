
from datetime import datetime


def create_student_performance_model(db, User):

    class StudentPerformance(db.Model):
        __tablename__ = "student_performance"

        id = db.Column(
            db.Integer,
            primary_key=True
        )

        student_id = db.Column(
            db.Integer,
            db.ForeignKey("users.id"),
            unique=True,
            nullable=False
        )

        aptitude_progress = db.Column(
            db.Float,
            default=0.0,
            nullable=False
        )

        coding_progress = db.Column(
            db.Float,
            default=0.0,
            nullable=False
        )

        created_at = db.Column(
            db.DateTime,
            default=datetime.utcnow,
            nullable=False
        )

        updated_at = db.Column(
            db.DateTime,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False
        )

        student = db.relationship(
            User,
            backref=db.backref(
                "performance",
                uselist=False
            )
        )

        def __repr__(self):
            return f"&lt;StudentPerformance student_id={self.student_id}&gt;"

    return StudentPerformance
