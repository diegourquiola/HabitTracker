from flask import Blueprint, jsonify
from datetime import date
from database import get_db
from streaks import current_streak, longest_streak

completions_bp = Blueprint("completions", __name__, url_prefix="/api")

@completions_bp.route("/habits/<int:habit_id>/complete", methods=["POST"])
def complete(habit_id):
    today = date.today().isoformat()
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO completions (habit_id, completed_date) VALUES (?, ?)",
                (habit_id, today)
            )
    except Exception:
        pass  # UNIQUE constraint — already completed today
    return jsonify({"habit_id": habit_id, "completed_date": today}), 200

@completions_bp.route("/habits/<int:habit_id>/complete", methods=["DELETE"])
def uncomplete(habit_id):
    today = date.today().isoformat()
    with get_db() as conn:
        conn.execute(
            "DELETE FROM completions WHERE habit_id=? AND completed_date=?",
            (habit_id, today)
        )
    return "", 204

@completions_bp.route("/habits/<int:habit_id>/stats", methods=["GET"])
def stats(habit_id):
    today = date.today().isoformat()
    with get_db() as conn:
        habit = conn.execute("SELECT * FROM habits WHERE id=?", (habit_id,)).fetchone()
        if habit is None:
            return jsonify({"error": "not found"}), 404
        rows = conn.execute(
            "SELECT completed_date FROM completions WHERE habit_id=? ORDER BY completed_date",
            (habit_id,)
        ).fetchall()
    dates = [r["completed_date"] for r in rows]
    return jsonify({
        "habit": dict(habit),
        "current_streak": current_streak(dates, today),
        "longest_streak": longest_streak(dates),
        "history": dates,
    })
