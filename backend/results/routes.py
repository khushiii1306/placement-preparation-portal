
from flask import request, jsonify
from app import db, User
from . import results_bp

from mock_test.models import TestResult, MockTest, Question
from results.models import ResultAnswer


# Helper: Check student and result ownership
def get_student_result(result_id):
    student_id = request.args.get("student_id", type=int)

    if not student_id:
        return None, None, (
            jsonify({"message": "Student ID is required"}), 400
        )

    student = db.session.get(User, student_id)

    if not student:
        return None, None, (
            jsonify({"message": "Student not found"}), 404
        )

    result = TestResult.query.filter_by(
        id=result_id,
        student_id=student_id
    ).first()

    if not result:
        return None, None, (
            jsonify({"message": "Result not found"}), 404
        )

    return student, result, None


# API 1: View Particular Result
@results_bp.route("/<int:result_id>", methods=["GET"])
def view_result(result_id):

    student, result, error = get_student_result(result_id)

    if error:
        return error

    test = db.session.get(MockTest, result.mock_test_id)

    total = result.total_questions
    attempted = ResultAnswer.query.filter(
        ResultAnswer.result_id == result.id,
        ResultAnswer.selected_answer.isnot(None)
    ).count()

    unattempted = total - attempted
    total_marks = test.total_marks if test else 0

    percentage = (
        (result.score / total_marks) * 100
        if total_marks else 0
    )

    return jsonify({
        "result_id": result.id,
        "test_name": test.title if test else None,
        "total_questions": total,
        "attempted": attempted,
        "correct": result.correct_answers,
        "wrong": result.incorrect_answers,
        "unattempted": unattempted,
        "total_marks": total_marks,
        "obtained_marks": result.score,
        "percentage": round(percentage, 2),
        "attempted_at": (
            result.attempted_at.isoformat()
            if result.attempted_at else None
        )
    }), 200


# API 2: Answer Review
@results_bp.route("/<int:result_id>/review", methods=["GET"])
def answer_review(result_id):

    student, result, error = get_student_result(result_id)

    if error:
        return error

    answers = ResultAnswer.query.filter_by(
        result_id=result.id
    ).all()

    review = []

    for answer in answers:

        question = db.session.get(Question, answer.question_id)

        if not question:
            continue

        review.append({
            "question_id": question.id,
            "question": question.question_text,
            "option_a": question.option_a,
            "option_b": question.option_b,
            "option_c": question.option_c,
            "option_d": question.option_d,
            "selected_answer": answer.selected_answer,
            "correct_answer": question.correct_answer,
            "status": (
                "Unattempted"
                if answer.selected_answer is None
                else "Correct" if answer.is_correct
                else "Incorrect"
            ),
            "explanation": None
        })

    return jsonify({
        "result_id": result.id,
        "answers": review
    }), 200


# API 3: Result History
@results_bp.route("/history", methods=["GET"])
def result_history():

    student_id = request.args.get("student_id", type=int)

    if not student_id:
        return jsonify({"message": "Student ID is required"}), 400

    student = db.session.get(User, student_id)

    if not student:
        return jsonify({"message": "Student not found"}), 404

    results = TestResult.query.filter_by(
        student_id=student_id
    ).order_by(
        TestResult.attempted_at.desc()
    ).all()

    history = []

    for result in results:

        test = db.session.get(MockTest, result.mock_test_id)

        total_marks = test.total_marks if test else 0

        percentage = (
            (result.score / total_marks) * 100
            if total_marks else 0
        )

        history.append({
            "result_id": result.id,
            "test_name": test.title if test else None,
            "date": (
                result.attempted_at.isoformat()
                if result.attempted_at else None
            ),
            "obtained_marks": result.score,
            "total_marks": total_marks,
            "percentage": round(percentage, 2)
        })

    return jsonify(history), 200


# API 4: Performance Summary
@results_bp.route("/performance", methods=["GET"])
def performance_summary():

    student_id = request.args.get("student_id", type=int)

    if not student_id:
        return jsonify({"message": "Student ID is required"}), 400

    student = db.session.get(User, student_id)

    if not student:
        return jsonify({"message": "Student not found"}), 404

    results = TestResult.query.filter_by(
        student_id=student_id
    ).order_by(
        TestResult.attempted_at.desc()
    ).all()

    total_tests = len(results)

    scores = [result.score for result in results]

    percentages = []

    for result in results:

        test = db.session.get(MockTest, result.mock_test_id)

        if test and test.total_marks > 0:
            percentages.append(
                (result.score / test.total_marks) * 100
            )

    average_score = (
        sum(scores) / len(scores) if scores else 0
    )

    highest_score = max(scores) if scores else 0

    average_percentage = (
        sum(percentages) / len(percentages)
        if percentages else 0
    )

    recent = []

    for result in results[:5]:

        test = db.session.get(MockTest, result.mock_test_id)

        total_marks = test.total_marks if test else 0

        percentage = (
            result.score / total_marks * 100
            if total_marks else 0
        )

        recent.append({
            "test_name": test.title if test else None,
            "score": result.score,
            "total_marks": total_marks,
            "percentage": round(percentage, 2)
        })

    return jsonify({
        "total_tests_attempted": total_tests,
        "average_score": round(average_score, 2),
        "highest_score": highest_score,
        "overall_performance_percentage": round(
            average_percentage, 2
        ),
        "recent_performance": recent
    }), 200
