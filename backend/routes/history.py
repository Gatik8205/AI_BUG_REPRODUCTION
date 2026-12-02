from flask import Blueprint, request, jsonify
from database import get_db
import json

history_bp = Blueprint("history", __name__)

@history_bp.route("/history", methods=["GET"])
def history():
    """
    Returns paginated list of past bug reports from the database.

    Query params:
        page  (int, default 1)
        limit (int, default 10)

    Response:
        {
          "reports": [ { "id", "language", "code", "bugs", "fix", "created_at" } ],
          "total": N,
          "page": 1
        }
    """
    try:
        page = int(request.args.get("page", 1))
        if page < 1:
            page = 1
    except (ValueError, TypeError):
        page = 1

    try:
        limit = int(request.args.get("limit", 10))
        if limit < 1:
            limit = 10
    except (ValueError, TypeError):
        limit = 10

    offset = (page - 1) * limit

    conn = get_db()

    total = conn.execute("SELECT COUNT(*) FROM bug_reports").fetchone()[0]
    rows  = conn.execute(
        "SELECT * FROM bug_reports ORDER BY created_at DESC LIMIT ? OFFSET ?",
        (limit, offset)
    ).fetchall()
    conn.close()

    reports = []
    for row in rows:
        try:
            bugs = json.loads(row["bugs"] or "[]")
        except json.JSONDecodeError:
            bugs = []

        reports.append({
            "id":         row["id"],
            "language":   row["language"],
            "code":       row["code"],
            "bugs":       bugs,
            "fix":        row["fix"],
            "created_at": row["created_at"]
        })

    return jsonify({"reports": reports, "total": total, "page": page}), 200


@history_bp.route("/history/<int:report_id>", methods=["DELETE"])
def delete_report(report_id):
    """Delete a specific report by ID."""
    conn = get_db()
    conn.execute("DELETE FROM bug_reports WHERE id = ?", (report_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Deleted"}), 200
