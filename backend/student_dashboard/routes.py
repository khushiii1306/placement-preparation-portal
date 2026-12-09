
from flask import jsonify
from flask_jwt_extended import get_jwt_identity


def register_student_dashboard_routes(app, db, User, role_required):

    @app.route("/api/student/dashboard", methods=["GET"])
    @role_required("STUDENT")
    def student_dashboard():

        user_id = get_jwt_identity()

        student = db.session.get(User, int(user_id))

        if not student:
            return jsonify({
                "message": "Student not found"
            }), 404

        # Fetch student performance from database
        performance = student.performance

        aptitude = (
            performance.aptitude_progress
            if performance else 0
        )

        coding = (
            performance.coding_progress
            if performance else 0
        )

        # Calculate overall progress
        overall = round((aptitude + coding) / 2, 2)

        return jsonify({
            "message": "Student dashboard data fetched successfully",

            "student": {
                "id": student.id,
                "name": student.name,
                "email": student.email,
                "role": student.role
            },

            "stats": {
                "aptitude_progress": aptitude,
                "coding_progress": coding,
                "mock_tests_attempted": 0,
                "overall_progress": overall
            },

            "recent_results": []

        }), 200
