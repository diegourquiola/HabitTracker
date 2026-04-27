# Habit Tracker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Flask + SQLite + vanilla JS habit tracking web app where users add habits, check them off daily, and see current and longest streaks per habit.

**Architecture:** Flask serves a single HTML shell at `/`; all data is loaded via `fetch()` calls to a JSON REST API. Streak logic lives in a pure `streaks.py` module with no DB calls, making it trivially unit-testable. SQLite enforces the "one completion per habit per day" rule at the DB level via a UNIQUE constraint.

**Tech Stack:** Python 3, Flask, SQLite (stdlib `sqlite3`), pytest, vanilla JS/HTML/CSS

---

## File Map

| File | Responsibility |
|------|---------------|
| `app.py` | Flask app factory, blueprint registration, DB init on startup |
| `database.py` | `get_db()` connection helper, `init_db()` schema creation |
| `streaks.py` | Pure functions: `current_streak()`, `longest_streak()`, date helpers |
| `routes/habits.py` | CRUD endpoints: GET/POST/PUT/DELETE `/api/habits` |
| `routes/completions.py` | POST/DELETE `/api/habits/<id>/complete` + GET stats |
| `templates/index.html` | Single HTML shell — no Jinja rendering, just a mount point |
| `static/css/style.css` | Layout, card styles, color tag, checkbox, modal |
| `static/js/app.js` | All frontend logic: fetch, render, events, modals |
| `tests/test_streaks.py` | Unit tests for streak pure functions |
| `tests/test_api.py` | Integration tests for all REST endpoints |

---

### Task 1: Project Scaffolding

**Files:**
- Create: `app.py`
- Create: `database.py`
- Create: `routes/__init__.py`
- Create: `routes/habits.py`
- Create: `routes/completions.py`
- Create: `templates/index.html`
- Create: `static/css/style.css`
- Create: `static/js/app.js`
- Create: `tests/__init__.py`
- Create: `requirements.txt`
- Create: `.gitignore`

- [ ] **Step 1: Create the directory structure**

```bash
cd /Users/diegourquiola08/HabitTracker
mkdir -p routes templates static/css static/js tests
touch app.py database.py streaks.py
touch routes/__init__.py routes/habits.py routes/completions.py
touch templates/index.html static/css/style.css static/js/app.js
touch tests/__init__.py tests/test_streaks.py tests/test_api.py
```

- [ ] **Step 2: Create requirements.txt**

```
flask>=3.0.0
pytest>=8.0.0
```

- [ ] **Step 3: Create .gitignore**

```
habits.db
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/
```

- [ ] **Step 4: Install dependencies**

```bash
cd /Users/diegourquiola08/HabitTracker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Expected: Flask and pytest install without errors.

- [ ] **Step 5: Commit scaffolding**

```bash
git init
git add .
git commit -m "chore: initial project scaffolding"
```

---

### Task 2: Database Module

**Files:**
- Modify: `database.py`

- [ ] **Step 1: Write `database.py`**

```python
import sqlite3
import os

DATABASE = os.path.join(os.path.dirname(__file__), "habits.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS habits (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    description TEXT,
    color       TEXT DEFAULT '#60a5fa',
    created_at  TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS completions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    habit_id       INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE,
    completed_date TEXT NOT NULL,
    UNIQUE(habit_id, completed_date)
);
"""

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript(SCHEMA)
```

- [ ] **Step 2: Verify DB initializes without error**

```bash
python3 -c "from database import init_db; init_db(); print('OK')"
```

Expected output: `OK` and a `habits.db` file created.

- [ ] **Step 3: Commit**

```bash
git add database.py
git commit -m "feat: database schema and connection helper"
```

---

### Task 3: Streak Pure Functions

**Files:**
- Modify: `streaks.py`
- Modify: `tests/test_streaks.py`

- [ ] **Step 1: Write all failing tests first**

```python
# tests/test_streaks.py
import pytest
from streaks import current_streak, longest_streak

TODAY = "2026-04-26"
YESTERDAY = "2026-04-25"

class TestCurrentStreak:
    def test_empty_history_returns_zero(self):
        assert current_streak([], TODAY) == 0

    def test_single_entry_today(self):
        assert current_streak([TODAY], TODAY) == 1

    def test_single_entry_yesterday_streak_alive(self):
        # Streak should not break just because today isn't logged yet
        assert current_streak([YESTERDAY], TODAY) == 1

    def test_two_consecutive_days_ending_today(self):
        assert current_streak([YESTERDAY, TODAY], TODAY) == 2

    def test_gap_breaks_streak(self):
        # 3 days ago and today — gap in the middle
        assert current_streak(["2026-04-23", TODAY], TODAY) == 1

    def test_consecutive_run_not_including_today_or_yesterday(self):
        # Last activity was 3 days ago — streak is 0
        assert current_streak(["2026-04-22", "2026-04-23"], TODAY) == 0

    def test_longer_consecutive_run(self):
        dates = ["2026-04-22", "2026-04-23", "2026-04-24", "2026-04-25", TODAY]
        assert current_streak(dates, TODAY) == 5

    def test_duplicate_dates_ignored(self):
        assert current_streak([TODAY, TODAY, TODAY], TODAY) == 1


class TestLongestStreak:
    def test_empty_history_returns_zero(self):
        assert longest_streak([]) == 0

    def test_single_entry(self):
        assert longest_streak([TODAY]) == 1

    def test_two_consecutive_days(self):
        assert longest_streak([YESTERDAY, TODAY]) == 2

    def test_gap_resets_current_but_tracks_longest(self):
        dates = ["2026-04-20", "2026-04-21", "2026-04-22", "2026-04-25", TODAY]
        assert longest_streak(dates) == 3

    def test_all_consecutive(self):
        dates = ["2026-04-22", "2026-04-23", "2026-04-24", "2026-04-25", TODAY]
        assert longest_streak(dates) == 5

    def test_duplicate_dates_ignored(self):
        assert longest_streak([TODAY, TODAY]) == 1
```

- [ ] **Step 2: Run tests to confirm they all fail**

```bash
pytest tests/test_streaks.py -v
```

Expected: all tests FAIL with `ImportError` or `ModuleNotFoundError`.

- [ ] **Step 3: Implement `streaks.py`**

```python
from datetime import date, timedelta

def _to_date(s: str) -> date:
    return date.fromisoformat(s)

def _prev_day(s: str) -> str:
    return (_to_date(s) - timedelta(days=1)).isoformat()

def _days_between(a: str, b: str) -> int:
    return (_to_date(b) - _to_date(a)).days

def current_streak(completions: list, today: str) -> int:
    dates = sorted(set(completions), reverse=True)
    if not dates:
        return 0

    cursor = today if today in dates else _prev_day(today)

    streak = 0
    for d in dates:
        if d == cursor:
            streak += 1
            cursor = _prev_day(cursor)
        elif d < cursor:
            break
    return streak

def longest_streak(completions: list) -> int:
    dates = sorted(set(completions))
    if not dates:
        return 0

    longest = current = 1
    for i in range(1, len(dates)):
        if _days_between(dates[i - 1], dates[i]) == 1:
            current += 1
            longest = max(longest, current)
        else:
            current = 1
    return longest
```

- [ ] **Step 4: Run tests to confirm they all pass**

```bash
pytest tests/test_streaks.py -v
```

Expected: all 14 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add streaks.py tests/test_streaks.py
git commit -m "feat: streak algorithm with full test coverage"
```

---

### Task 4: Flask App Factory + Habit CRUD Routes

**Files:**
- Modify: `app.py`
- Modify: `routes/habits.py`

- [ ] **Step 1: Write `app.py`**

```python
from flask import Flask
from database import init_db
from routes.habits import habits_bp
from routes.completions import completions_bp

def create_app():
    app = Flask(__name__)
    init_db()

    app.register_blueprint(habits_bp)
    app.register_blueprint(completions_bp)

    @app.route("/")
    def index():
        return app.send_static_file("index.html") if False else \
               app.render_template_or_send("index.html")

    return app

# simpler version — Flask can serve templates directly
def create_app():
    app = Flask(__name__)
    init_db()

    app.register_blueprint(habits_bp)
    app.register_blueprint(completions_bp)

    @app.route("/")
    def index():
        from flask import render_template
        return render_template("index.html")

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
```

- [ ] **Step 2: Write `routes/habits.py`**

```python
from flask import Blueprint, request, jsonify
from database import get_db

habits_bp = Blueprint("habits", __name__, url_prefix="/api")

@habits_bp.route("/habits", methods=["GET"])
def list_habits():
    from datetime import date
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
```

- [ ] **Step 3: Verify Flask starts**

```bash
source .venv/bin/activate
python3 app.py
```

Expected: Flask dev server starts on http://127.0.0.1:5000 with no errors. `Ctrl+C` to stop.

- [ ] **Step 4: Commit**

```bash
git add app.py routes/habits.py
git commit -m "feat: Flask app factory and habit CRUD routes"
```

---

### Task 5: Completion + Stats Routes

**Files:**
- Modify: `routes/completions.py`

- [ ] **Step 1: Write `routes/completions.py`**

```python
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
        pass  # UNIQUE constraint — already completed today, that's fine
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
```

- [ ] **Step 2: Quick smoke test with curl (server must be running)**

Start server in one terminal: `python3 app.py`

```bash
# Create a habit
curl -s -X POST http://localhost:5000/api/habits \
  -H "Content-Type: application/json" \
  -d '{"name": "Morning Run"}' | python3 -m json.tool

# Log completion
curl -s -X POST http://localhost:5000/api/habits/1/complete | python3 -m json.tool

# Check stats
curl -s http://localhost:5000/api/habits/1/stats | python3 -m json.tool
```

Expected: JSON responses with correct fields and `current_streak: 1`.

- [ ] **Step 3: Commit**

```bash
git add routes/completions.py
git commit -m "feat: completion toggle and stats endpoint"
```

---

### Task 6: API Integration Tests

**Files:**
- Modify: `tests/test_api.py`

- [ ] **Step 1: Write all integration tests**

```python
# tests/test_api.py
import pytest
import os
import tempfile
from app import create_app
import database

@pytest.fixture
def client(monkeypatch, tmp_path):
    db_file = str(tmp_path / "test.db")
    monkeypatch.setattr(database, "DATABASE", db_file)
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c

class TestHabitCRUD:
    def test_list_habits_empty(self, client):
        r = client.get("/api/habits")
        assert r.status_code == 200
        assert r.get_json() == []

    def test_create_habit(self, client):
        r = client.post("/api/habits", json={"name": "Read"})
        assert r.status_code == 201
        data = r.get_json()
        assert data["name"] == "Read"
        assert data["completed_today"] is False

    def test_create_habit_missing_name(self, client):
        r = client.post("/api/habits", json={})
        assert r.status_code == 400

    def test_update_habit(self, client):
        client.post("/api/habits", json={"name": "Read"})
        r = client.put("/api/habits/1", json={"name": "Read Books", "color": "#ff0000"})
        assert r.status_code == 200
        assert r.get_json()["name"] == "Read Books"

    def test_delete_habit(self, client):
        client.post("/api/habits", json={"name": "Read"})
        r = client.delete("/api/habits/1")
        assert r.status_code == 204
        habits = client.get("/api/habits").get_json()
        assert habits == []


class TestCompletions:
    def test_complete_habit(self, client):
        client.post("/api/habits", json={"name": "Run"})
        r = client.post("/api/habits/1/complete")
        assert r.status_code == 200

    def test_complete_twice_is_idempotent(self, client):
        client.post("/api/habits", json={"name": "Run"})
        client.post("/api/habits/1/complete")
        r = client.post("/api/habits/1/complete")
        assert r.status_code == 200  # no error on duplicate

    def test_uncomplete_habit(self, client):
        client.post("/api/habits", json={"name": "Run"})
        client.post("/api/habits/1/complete")
        r = client.delete("/api/habits/1/complete")
        assert r.status_code == 204

    def test_completed_today_flag_reflects_completion(self, client):
        client.post("/api/habits", json={"name": "Run"})
        client.post("/api/habits/1/complete")
        habits = client.get("/api/habits").get_json()
        assert habits[0]["completed_today"] is True

    def test_stats_returns_streak(self, client):
        client.post("/api/habits", json={"name": "Run"})
        client.post("/api/habits/1/complete")
        r = client.get("/api/habits/1/stats")
        assert r.status_code == 200
        data = r.get_json()
        assert data["current_streak"] >= 1
        assert data["longest_streak"] >= 1
        assert isinstance(data["history"], list)

    def test_stats_not_found(self, client):
        r = client.get("/api/habits/999/stats")
        assert r.status_code == 404
```

- [ ] **Step 2: Run all tests**

```bash
pytest tests/ -v
```

Expected: all tests PASS (14 streak unit tests + 11 integration tests = 25 total).

- [ ] **Step 3: Commit**

```bash
git add tests/test_api.py
git commit -m "test: API integration test suite"
```

---

### Task 7: HTML Shell

**Files:**
- Modify: `templates/index.html`

- [ ] **Step 1: Write `templates/index.html`**

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Habit Tracker</title>
  <link rel="stylesheet" href="/static/css/style.css" />
</head>
<body>
  <div id="app">
    <header>
      <h1>Habit Tracker</h1>
      <p id="today-date"></p>
      <button id="add-btn">+ Add Habit</button>
    </header>

    <main id="habit-list"></main>

    <!-- Add/Edit Modal -->
    <div id="modal-overlay" class="hidden">
      <div id="modal">
        <h2 id="modal-title">Add Habit</h2>
        <form id="habit-form">
          <input type="hidden" id="habit-id" />
          <label for="habit-name">Name *</label>
          <input type="text" id="habit-name" required placeholder="e.g. Morning Run" />
          <label for="habit-desc">Description</label>
          <input type="text" id="habit-desc" placeholder="Optional" />
          <label for="habit-color">Color</label>
          <input type="color" id="habit-color" value="#60a5fa" />
          <div class="modal-actions">
            <button type="button" id="modal-cancel">Cancel</button>
            <button type="submit" id="modal-save">Save</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Detail Modal -->
    <div id="detail-overlay" class="hidden">
      <div id="detail-modal">
        <button id="detail-close">✕</button>
        <div id="detail-color-bar"></div>
        <h2 id="detail-name"></h2>
        <p id="detail-desc"></p>
        <div class="streak-stats">
          <div class="stat">
            <span class="stat-value" id="detail-current-streak">—</span>
            <span class="stat-label">Current Streak</span>
          </div>
          <div class="stat">
            <span class="stat-value" id="detail-longest-streak">—</span>
            <span class="stat-label">Longest Streak</span>
          </div>
        </div>
        <h3>History</h3>
        <ul id="detail-history"></ul>
        <div class="detail-actions">
          <button id="detail-edit">Edit</button>
          <button id="detail-delete" class="danger">Delete</button>
        </div>
      </div>
    </div>
  </div>

  <script src="/static/js/app.js"></script>
</body>
</html>
```

- [ ] **Step 2: Commit**

```bash
git add templates/index.html
git commit -m "feat: HTML shell with today view and modals"
```

---

### Task 8: CSS Styles

**Files:**
- Modify: `static/css/style.css`

- [ ] **Step 1: Write `static/css/style.css`**

```css
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: system-ui, sans-serif;
  background: #f8fafc;
  color: #1e293b;
  min-height: 100vh;
}

#app { max-width: 640px; margin: 0 auto; padding: 1.5rem 1rem; }

header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
}
header h1 { font-size: 1.5rem; font-weight: 700; flex: 1; }
#today-date { color: #64748b; font-size: 0.9rem; }
#add-btn {
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 0.5rem 1rem;
  cursor: pointer;
  font-size: 0.95rem;
}
#add-btn:hover { background: #2563eb; }

/* Habit Cards */
.habit-card {
  background: white;
  border-radius: 12px;
  padding: 1rem 1.25rem;
  margin-bottom: 0.75rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.07);
  cursor: pointer;
  transition: box-shadow 0.15s;
}
.habit-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.1); }

.color-dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  flex-shrink: 0;
}

.habit-info { flex: 1; min-width: 0; }
.habit-info h3 { font-size: 1rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.habit-info .streak { font-size: 0.8rem; color: #64748b; margin-top: 2px; }

.habit-checkbox {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  border: 2px solid #cbd5e1;
  background: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.15s, border-color 0.15s;
}
.habit-checkbox.checked {
  background: #22c55e;
  border-color: #22c55e;
  color: white;
}
.habit-checkbox.checked::after { content: "✓"; font-size: 14px; font-weight: 700; }

.empty-state {
  text-align: center;
  color: #94a3b8;
  padding: 3rem 0;
  font-size: 1rem;
}

/* Modal */
.hidden { display: none !important; }

#modal-overlay, #detail-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

#modal, #detail-modal {
  background: white;
  border-radius: 16px;
  padding: 1.5rem;
  width: min(480px, 90vw);
  max-height: 90vh;
  overflow-y: auto;
  position: relative;
}

#modal h2, #detail-modal h2 { margin-bottom: 1.25rem; }

#habit-form label { display: block; font-size: 0.85rem; font-weight: 600; margin: 0.75rem 0 0.3rem; color: #475569; }
#habit-form input[type="text"] {
  width: 100%;
  padding: 0.5rem 0.75rem;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  font-size: 0.95rem;
}
#habit-form input[type="color"] { height: 36px; border: 1px solid #cbd5e1; border-radius: 8px; cursor: pointer; width: 60px; }

.modal-actions { display: flex; gap: 0.75rem; justify-content: flex-end; margin-top: 1.25rem; }
.modal-actions button {
  padding: 0.5rem 1.25rem;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  font-size: 0.95rem;
}
#modal-cancel { background: #f1f5f9; color: #475569; }
#modal-save { background: #3b82f6; color: white; }
#modal-save:hover { background: #2563eb; }

/* Detail Modal */
#detail-close {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: none;
  border: none;
  font-size: 1.1rem;
  cursor: pointer;
  color: #64748b;
}
#detail-color-bar { height: 6px; border-radius: 4px; margin-bottom: 1rem; }
#detail-desc { color: #64748b; font-size: 0.9rem; margin-top: 0.25rem; margin-bottom: 1rem; }

.streak-stats { display: flex; gap: 2rem; margin-bottom: 1.25rem; }
.stat { display: flex; flex-direction: column; align-items: center; }
.stat-value { font-size: 2rem; font-weight: 700; color: #3b82f6; }
.stat-label { font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; }

#detail-history { list-style: none; max-height: 200px; overflow-y: auto; margin-top: 0.5rem; }
#detail-history li { font-size: 0.9rem; padding: 0.3rem 0; border-bottom: 1px solid #f1f5f9; color: #475569; }

.detail-actions { display: flex; gap: 0.75rem; margin-top: 1.5rem; }
.detail-actions button {
  padding: 0.5rem 1.25rem;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  font-size: 0.95rem;
}
#detail-edit { background: #f1f5f9; color: #475569; }
button.danger { background: #fee2e2; color: #dc2626; }
button.danger:hover { background: #fecaca; }
```

- [ ] **Step 2: Commit**

```bash
git add static/css/style.css
git commit -m "feat: CSS styles for cards, modals, and streaks"
```

---

### Task 9: Frontend JavaScript

**Files:**
- Modify: `static/js/app.js`

- [ ] **Step 1: Write `static/js/app.js`**

```javascript
const API = "/api";
let habits = [];

// ── State helpers ──────────────────────────────────────────────────────────
async function fetchHabits() {
  const res = await fetch(`${API}/habits`);
  habits = await res.json();
  renderHabits();
}

// ── Render ─────────────────────────────────────────────────────────────────
function renderHabits() {
  const list = document.getElementById("habit-list");
  if (habits.length === 0) {
    list.innerHTML = `<p class="empty-state">No habits yet — add one to get started!</p>`;
    return;
  }
  list.innerHTML = habits.map(habitCard).join("");
  list.querySelectorAll(".habit-checkbox").forEach(el => {
    el.addEventListener("click", e => {
      e.stopPropagation();
      toggleComplete(Number(el.dataset.id), el.classList.contains("checked"));
    });
  });
  list.querySelectorAll(".habit-card").forEach(el => {
    el.addEventListener("click", () => openDetail(Number(el.dataset.id)));
  });
}

function habitCard(h) {
  const checked = h.completed_today ? "checked" : "";
  return `
    <div class="habit-card" data-id="${h.id}">
      <span class="color-dot" style="background:${h.color}"></span>
      <div class="habit-info">
        <h3>${escHtml(h.name)}</h3>
        <span class="streak">🔥 ${h.current_streak ?? 0} day streak</span>
      </div>
      <div class="habit-checkbox ${checked}" data-id="${h.id}"></div>
    </div>`;
}

function escHtml(s) {
  return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}

// ── Toggle completion ──────────────────────────────────────────────────────
async function toggleComplete(id, wasChecked) {
  const method = wasChecked ? "DELETE" : "POST";
  await fetch(`${API}/habits/${id}/complete`, { method });
  await fetchHabits();
}

// ── Add / Edit Modal ───────────────────────────────────────────────────────
function openAddModal() {
  document.getElementById("modal-title").textContent = "Add Habit";
  document.getElementById("habit-id").value = "";
  document.getElementById("habit-name").value = "";
  document.getElementById("habit-desc").value = "";
  document.getElementById("habit-color").value = "#60a5fa";
  document.getElementById("modal-overlay").classList.remove("hidden");
  document.getElementById("habit-name").focus();
}

function openEditModal(h) {
  document.getElementById("modal-title").textContent = "Edit Habit";
  document.getElementById("habit-id").value = h.id;
  document.getElementById("habit-name").value = h.name;
  document.getElementById("habit-desc").value = h.description || "";
  document.getElementById("habit-color").value = h.color || "#60a5fa";
  document.getElementById("modal-overlay").classList.remove("hidden");
  document.getElementById("detail-overlay").classList.add("hidden");
  document.getElementById("habit-name").focus();
}

function closeModal() {
  document.getElementById("modal-overlay").classList.add("hidden");
}

async function saveHabit(e) {
  e.preventDefault();
  const id = document.getElementById("habit-id").value;
  const body = {
    name: document.getElementById("habit-name").value.trim(),
    description: document.getElementById("habit-desc").value.trim(),
    color: document.getElementById("habit-color").value,
  };
  const url = id ? `${API}/habits/${id}` : `${API}/habits`;
  const method = id ? "PUT" : "POST";
  await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  closeModal();
  await fetchHabits();
}

// ── Detail Modal ───────────────────────────────────────────────────────────
async function openDetail(id) {
  const res = await fetch(`${API}/habits/${id}/stats`);
  const data = await res.json();
  const h = data.habit;

  document.getElementById("detail-name").textContent = h.name;
  document.getElementById("detail-desc").textContent = h.description || "";
  document.getElementById("detail-color-bar").style.background = h.color;
  document.getElementById("detail-current-streak").textContent = data.current_streak;
  document.getElementById("detail-longest-streak").textContent = data.longest_streak;

  const histEl = document.getElementById("detail-history");
  histEl.innerHTML = data.history.length
    ? [...data.history].reverse().map(d => `<li>${d}</li>`).join("")
    : `<li style="color:#94a3b8">No completions yet</li>`;

  document.getElementById("detail-edit").onclick = () => openEditModal(h);
  document.getElementById("detail-delete").onclick = () => deleteHabit(id);
  document.getElementById("detail-overlay").classList.remove("hidden");
}

function closeDetail() {
  document.getElementById("detail-overlay").classList.add("hidden");
}

async function deleteHabit(id) {
  if (!confirm("Delete this habit and all its history?")) return;
  await fetch(`${API}/habits/${id}`, { method: "DELETE" });
  closeDetail();
  await fetchHabits();
}

// ── Init ───────────────────────────────────────────────────────────────────
function setTodayDate() {
  const opts = { weekday: "long", year: "numeric", month: "long", day: "numeric" };
  document.getElementById("today-date").textContent = new Date().toLocaleDateString(undefined, opts);
}

document.addEventListener("DOMContentLoaded", () => {
  setTodayDate();
  fetchHabits();

  document.getElementById("add-btn").addEventListener("click", openAddModal);
  document.getElementById("modal-cancel").addEventListener("click", closeModal);
  document.getElementById("habit-form").addEventListener("submit", saveHabit);
  document.getElementById("modal-overlay").addEventListener("click", e => {
    if (e.target === e.currentTarget) closeModal();
  });
  document.getElementById("detail-close").addEventListener("click", closeDetail);
  document.getElementById("detail-overlay").addEventListener("click", e => {
    if (e.target === e.currentTarget) closeDetail();
  });
});
```

- [ ] **Step 2: Commit**

```bash
git add static/js/app.js
git commit -m "feat: vanilla JS frontend — today view, modals, toggle"
```

---

### Task 10: Wire Up Streak Display + Final Integration

The `GET /api/habits` response doesn't include `current_streak` yet — we need to add it so the card can show it.

**Files:**
- Modify: `routes/habits.py`

- [ ] **Step 1: Add `current_streak` to the `GET /api/habits` response**

In `routes/habits.py`, update `list_habits()` to also fetch and compute the streak:

```python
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
```

- [ ] **Step 2: Run full test suite**

```bash
pytest tests/ -v
```

Expected: all 25 tests still PASS.

- [ ] **Step 3: Manual end-to-end test**

```bash
python3 app.py
```

Open http://127.0.0.1:5000 in a browser. Verify:
1. Empty state message shows
2. Click "+ Add Habit" → modal opens → fill in name + color → Save → card appears
3. Click the checkbox → it turns green, streak shows 1
4. Click checkbox again → unchecks, streak goes back to 0
5. Click the card → detail modal shows streak stats and history
6. Click Edit → edit modal pre-fills → save → card updates
7. Click Delete in detail → habit removed

- [ ] **Step 4: Final commit**

```bash
git add routes/habits.py
git commit -m "feat: include current_streak in habits list response"
```

---

## Self-Review

### Spec Coverage Check

| Spec requirement | Covered by |
|-----------------|-----------|
| Add, edit, delete habits | Tasks 4, 9, 10 |
| Check off habit for today (toggle) | Tasks 5, 9 |
| Current streak + longest streak | Tasks 3, 5 |
| Today view with all habits + checkbox | Tasks 7, 8, 9 |
| Habit detail view with history + stats | Tasks 5, 7, 8, 9 |
| REST API: all 7 endpoints | Tasks 4, 5 |
| pytest: streak unit tests | Task 3 |
| pytest: API integration tests | Task 6 |
| Color tag on cards | Tasks 4, 8, 9 |
| DB UNIQUE constraint | Task 2 |

All requirements covered. Nice-to-haves (heatmap, sort, archive) intentionally excluded per YAGNI — they can be added later.
