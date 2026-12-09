
from flask import request, jsonify
from app import db, User, role_required
from flask_jwt_extended import get_jwt_identity
from . import mock_test_bp
from .models import MockTest, Question, TestResult

# API 1: Get All Mock Tests
@mock_test_bp.route("/", methods=["GET"])
@role_required("STUDENT")
def get_mock_tests():

    tests = MockTest.query.all()

    return jsonify([
        {
            "id": test.id,
            "title": test.title,
            "description": test.description,
            "duration": test.duration,
            "total_questions": test.total_questions,
            "total_marks": test.total_marks
        }
        for test in tests
    ]), 200


# API 2: Get Questions of Selected Test
# API 2: Get Questions of Selected Test
@mock_test_bp.route("/<int:test_id>/questions", methods=["GET"])
@role_required("STUDENT")
def get_questions(test_id):

    test = db.session.get(MockTest, test_id)

    if not test:
        return jsonify({"message": "Mock test not found"}), 404

    questions = Question.query.filter_by(
        mock_test_id=test_id
    ).all()

    return jsonify({
        "test_id": test.id,
        "title": test.title,
        "duration": test.duration,
        "total_marks": test.total_marks,
        "questions": [
            {
                "id": q.id,
                "question_text": q.question_text,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d
            }
            for q in questions
        ]
    }), 200



# API 3: Submit Mock Test
# API 3: Submit Mock Test
@mock_test_bp.route("/<int:test_id>/submit", methods=["POST"])
@role_required("STUDENT")
def submit_test(test_id):
    from results.models import ResultAnswer

    data = request.get_json(silent=True) or {}
    student_id = int(get_jwt_identity())
    answers = data.get("answers")

    if not isinstance(answers, dict):
     return jsonify({"message": "Answers are required"}), 400

    test = db.session.get(MockTest, test_id)

    if not test:
        return jsonify({"message": "Mock test not found"}), 404

    student = db.session.get(User, student_id)

    if not student:
        return jsonify({"message": "Student not found"}), 404

    questions = Question.query.filter_by(
        mock_test_id=test_id
    ).all()

    if not questions:
        return jsonify({
            "message": "No questions available"
        }), 400

    correct = 0
    incorrect = 0
    attempted = 0

    answer_records = []

    for question in questions:

        selected = answers.get(str(question.id))

        if selected is not None:
            if not isinstance(selected, str):
                return jsonify({
                    "message": "Invalid answer format"
                }), 400

            selected = selected.strip().upper()

            if selected not in ["A", "B", "C", "D"]:
                return jsonify({
                    "message": "Answer must be A, B, C or D"
                }), 400

            attempted += 1

            is_correct = (
                selected == question.correct_answer.upper()
            )

            if is_correct:
                correct += 1
            else:
                incorrect += 1

        else:
            selected = None
            is_correct = False

        answer_records.append(
            (question.id, selected, is_correct)
        )

    total = len(questions)
    unattempted = total - attempted

    marks_per_question = test.total_marks / total

    score = round(correct * marks_per_question, 2)

    result = TestResult(
        student_id=student_id,
        mock_test_id=test_id,
        score=score,
        total_questions=total,
        correct_answers=correct,
        incorrect_answers=incorrect
    )

    try:

        db.session.add(result)
        db.session.flush()

        for question_id, selected, is_correct in answer_records:

            answer_record = ResultAnswer(
                result_id=result.id,
                question_id=question_id,
                selected_answer=selected,
                is_correct=is_correct
            )

            db.session.add(answer_record)

        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "message": "Unable to save test result"
        }), 500

    percentage = (
        (score / test.total_marks) * 100
        if test.total_marks else 0
    )

    return jsonify({
        "message": "Test submitted successfully",
        "result": {
            "result_id": result.id,
            "student_id": student_id,
            "test_id": test_id,
            "total_questions": total,
            "attempted": attempted,
            "correct_answers": correct,
            "incorrect_answers": incorrect,
            "unattempted": unattempted,
            "obtained_marks": score,
            "total_marks": test.total_marks,
            "percentage": round(percentage, 2)
        }
    }), 201


# API 4: Get Student Previous Results
# API 4: Get Student Previous Results
@mock_test_bp.route("/results/<int:student_id>", methods=["GET"])
@role_required("STUDENT")
def get_student_results(student_id):

    current_student_id = int(get_jwt_identity())

    if current_student_id != student_id:
        return jsonify({
            "message": "Unauthorized access"
        }), 403

    student = db.session.get(User, student_id)

    if not student:
        return jsonify({
            "message": "Student not found"
        }), 404

    results = TestResult.query.filter_by(
        student_id=student_id
    ).order_by(
        TestResult.attempted_at.desc()
    ).all()

    return jsonify([
        {
            "result_id": result.id,
            "test_id": result.mock_test_id,
            "test_title": result.mock_test.title,
            "score": result.score,
            "total_questions": result.total_questions,
            "correct_answers": result.correct_answers,
            "incorrect_answers": result.incorrect_answers,
            "attempted_at": (
                result.attempted_at.isoformat()
                if result.attempted_at else None
            )
        }
        for result in results
    ]), 200