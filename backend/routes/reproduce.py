from flask import Blueprint, request, jsonify
from services.sandbox import run_in_sandbox

reproduce_bp = Blueprint("reproduce", __name__)

@reproduce_bp.route("/reproduce", methods=["POST"])
def reproduce():
    """
    Runs the submitted code inside a Docker sandbox (no network,
    limited CPU/RAM, 10-second timeout). Returns stdout, stderr,
    exit code, and execution time.

    Request body:
        { "code": "...", "language": "python" }

    Response:
        {
          "stdout": "...",
          "stderr": "...",
          "exit_code": 0,
          "execution_time_ms": 123,
          "timed_out": false
        }
    """
    data = request.get_json()
    if not data or "code" not in data:
        return jsonify({"error": "Missing 'code' in request body"}), 400

    code     = data["code"]
    language = data.get("language", "python").lower()

    result = run_in_sandbox(code, language)
    return jsonify(result), 200
