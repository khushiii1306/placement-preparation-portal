
from app import db


# 1. Mock Test Table
class MockTest(db.Model):
    __tablename__ = "mock_tests"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    duration = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    total_marks = db.Column(db.Integer, nullable=False)

    questions = db.relationship(
        "Question",
        backref="mock_test",
        lazy=True,
        cascade="all, delete-orphan"
    )


# 2. Question Table
class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)

    mock_test_id = db.Column(
        db.Integer,
        db.ForeignKey("mock_tests.id"),
        nullable=False
    )

    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(500), nullable=False)
    option_b = db.Column(db.String(500), nullable=False)
    option_c = db.Column(db.String(500), nullable=False)
    option_d = db.Column(db.String(500), nullable=False)

    correct_answer = db.Column(db.String(1), nullable=False)


# 3. Test Result Table
class TestResult(db.Model):
    __tablename__ = "test_results"

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    mock_test_id = db.Column(
        db.Integer,
        db.ForeignKey("mock_tests.id"),
        nullable=False
    )

    score = db.Column(db.Float, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    correct_answers = db.Column(db.Integer, nullable=False)
    incorrect_answers = db.Column(db.Integer, nullable=False)

    attempted_at = db.Column(
        db.DateTime,
        server_default=db.func.now()

    )
    mock_test = db.relationship(
        "MockTest",
        backref="results"
    )
