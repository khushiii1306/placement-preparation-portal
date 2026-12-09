
from datetime import datetime


def create_company_model(db):

    class Company(db.Model):
        __tablename__ = "companies"

        id = db.Column(
            db.Integer,
            primary_key=True
        )

        company_name = db.Column(
            db.String(150),
            unique=True,
            nullable=False
        )

        created_at = db.Column(
            db.DateTime,
            default=datetime.utcnow,
            nullable=False
        )

        jobs = db.relationship(
            "Job",
            backref="company",
            cascade="all, delete-orphan",
            lazy=True
        )

        def __repr__(self):
            return f"<Company {self.company_name}>"

    return Company


def create_job_model(db, Company):

    class Job(db.Model):
        __tablename__ = "jobs"

        id = db.Column(
            db.Integer,
            primary_key=True
        )

        company_id = db.Column(
            db.Integer,
            db.ForeignKey("companies.id"),
            nullable=False
        )

        job_role = db.Column(
            db.String(150),
            nullable=False
        )

        eligibility = db.Column(
            db.Text,
            nullable=False
        )

        skills = db.Column(
            db.Text,
            nullable=False
        )

        package = db.Column(
            db.String(100)
        )

        deadline = db.Column(
            db.Date
        )

        apply_link = db.Column(
            db.String(500),
            nullable=False
        )

        created_at = db.Column(
            db.DateTime,
            default=datetime.utcnow,
            nullable=False
        )

        def __repr__(self):
            return f"<Job {self.job_role}>"

    return Job
