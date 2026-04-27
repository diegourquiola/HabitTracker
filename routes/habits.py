from flask import Blueprint, request, jsonify
from datetime import date
from database import get_db
from streaks import current_streak

habits_bp = Blueprint("habits", __name__, url_prefix="/api")

@habits_bp.route("/habits", methods=["GET"])
def list_habits():
    today = date.today().isoformat()
    with get_db() as conn:
        habits = conn.execute("SELECT * FROM habits ORDER BY created_at").fetchall()
        result = []
        for h in habits:
            row = dict(h)
            completed = conn.execute(
                "SELECT 1 FROM completions WHERE habit_id=? AND completed_date=?",
                (h["id"], today)
            ).fetchone()
            row["completed_today"] = completed is not None
            dates = [r["completed_date"] for r in conn.execute(
                "SELECT completed_date FROM completions WHERE habit_id=?", (h["id"],)
            ).fetchall()]
            row["current_streak"] = current_streak(dates, today)
            result.append(row)
    return jsonify(result)

@habits_bp.route("/habits", methods=["POST"])
def create_habit():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    description = data.get("description", "")
    color = data.get("color", "#60a5fa")
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO habits (name, description, color) VALUES (?, ?, ?)",
            (name, description, color)
        )
        habit_id = cur.lastrowid
        habit = dict(conn.execute("SELECT * FROM habits WHERE id=?", (habit_id,)).fetchone())
    habit["completed_today"] = False
    habit["current_streak"] = 0
    return jsonify(habit), 201

@habits_bp.route("/habits/<int:habit_id>", methods=["PUT"])
def update_habit(habit_id):
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    description = data.get("description", "")
    color = data.get("color", "#60a5fa")
    with get_db() as conn:
        conn.execute(
            "UPDATE habits SET name=?, description=?, color=? WHERE id=?",
            (name, description, color, habit_id)
        )
        habit = conn.execute("SELECT * FROM habits WHERE id=?", (habit_id,)).fetchone()
    if habit is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(habit))

@habits_bp.route("/habits/<int:habit_id>", methods=["DELETE"])
def delete_habit(habit_id):
    with get_db() as conn:
        conn.execute("DELETE FROM habits WHERE id=?", (habit_id,))
    return "", 204
