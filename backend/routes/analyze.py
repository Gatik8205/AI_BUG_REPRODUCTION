from flask import Blueprint, request, jsonify
from services.analyzer import analyze_code

analyze_bp = Blueprint("analyze", __name__)

@analyze_bp.route("/analyze", methods=["POST"])
def analyze():
    """
    Accepts code and language, runs AST static analysis +
    CodeBERT-based bug detection. Returns a list of detected bugs.

    Request body:
        { "code": "...", "language": "python" }

    Response:
        {
          "bugs": [
            { "type": "...", "line": N, "severity": "high|medium|low", "message": "..." }
          ],
          "summary": "..."
        }
    """
    data = request.get_json()
    if not data or "code" not in data:
        return jsonify({"error": "Missing 'code' in request body"}), 400

    code     = data["code"]
    language = data.get("language", "python").lower()

    if not code.strip():
        return jsonify({"error": "Code cannot be empty"}), 400

    result = analyze_code(code, language)
    return jsonify(result), 200
