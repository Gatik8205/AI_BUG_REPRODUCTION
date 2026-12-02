from flask import Blueprint, request, jsonify
from services.ai_fix import generate_fix
from database import get_db
import json

fix_bp = Blueprint("fix", __name__)

@fix_bp.route("/fix", methods=["POST"])
def fix():
    """
    Sends the buggy code + detected bugs to Llama 3 (via Ollama).
    Returns an AI-generated corrected version with explanation.

    Request body:
        {
          "code": "...",
          "language": "python",
          "bugs": [ { "type": "...", "line": N, "message": "..." } ]
        }

    Response:
        {
          "fixed_code": "...",
          "explanation": "...",
          "changes": [ "..." ]
        }
    """
    data = request.get_json()
    if not data or "code" not in data:
        return jsonify({"error": "Missing 'code' in request body"}), 400

    code     = data["code"]
    language = data.get("language", "python").lower()
    bugs     = data.get("bugs", [])
    model    = data.get("model")

    result = generate_fix(code, language, bugs, model)

    # Save to history
    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO bug_reports (language, code, bugs, fix) VALUES (?, ?, ?, ?)",
            (language, code, json.dumps(bugs), result.get("fixed_code", ""))
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[DB] Failed to save report: {e}")

    return jsonify(result), 200
