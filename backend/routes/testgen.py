from flask import Blueprint, request, jsonify
from services.test_generator import generate_tests

testgen_bp = Blueprint("testgen", __name__)

@testgen_bp.route("/testgen", methods=["POST"])
def testgen():
    """
    Auto-generates unit test cases for a submitted function using AI.

    Request body:
        { "code": "...", "language": "python" }

    Response:
        {
          "tests": "...",     -- full test file as a string
          "framework": "pytest | junit | googletest"
        }
    """
    data = request.get_json()
    if not data or "code" not in data:
        return jsonify({"error": "Missing 'code' in request body"}), 400

    code     = data["code"]
    language = data.get("language", "python").lower()
    model    = data.get("model")

    result = generate_tests(code, language, model)
    return jsonify(result), 200
