# Habit Tracker — Project Plan

## Overview

A simple habit tracking web app built with Python/Flask, SQLite, and vanilla JavaScript.
Users add habits they want to build, check them off daily, and see their current and
longest streak per habit. The streak calculation is the one algorithmic piece that makes
this more than pure CRUD.

**Target difficulty:** Junior year — one backend, one database, no auth, no deployment required.
**Estimated scope:** 2-3 weeks solo.

---

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | Python 3, Flask                     |
| Database   | SQLite (file-based, no server)      |
| Frontend   | Vanilla JavaScript, HTML, CSS       |
| Testing    | pytest                              |

---

## Features

### Core (must have)
- Add, edit, and delete habits (name, optional description, optional color tag)
- Check off a habit for today (toggle on/off)
- View current streak and longest streak per habit
- Today view: all habits listed with a checkbox for the current day
- Habit detail view: full completion history and streak stats

### Nice to have (if time allows)
- Weekly completion grid (GitHub-style heatmap per habit)
- Sort habits by streak length or alphabetically
- Mark a habit as archived instead of deleting it

---

## Database Schema

### `habits` table
```sql
CREATE TABLE habits (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    description TEXT,
    color       TEXT DEFAULT '#60a5fa',
    created_at  TEXT NOT NULL DEFAULT (date('now'))
);
```

### `completions` table
```sql
CREATE TABLE completions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    habit_id       INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE,
    completed_date TEXT NOT NULL,
    UNIQUE(habit_id, completed_date)
);
```

The `UNIQUE` constraint on `(habit_id, completed_date)` prevents double-logging
the same habit on the same day at the database level.

---

## Streak Algorithm

This is the most interesting piece of logic in the project.

### Current streak
Starting from today, count backwards through consecutive days that have a completion logged.
If today has no completion yet, start from yesterday (so the streak isn't broken just because
the user hasn't checked in yet today).

```python
def current_streak(completions: list[str], today: str) -> int:
    dates = sorted(set(completions), reverse=True)
    if not dates:
        return 0

    # Allow streak to still be alive if today isn't logged yet
    cursor = today if today in dates else yesterday(today)

    streak = 0
    for date in dates:
        if date == cursor:
            streak += 1
            cursor = previous_day(cursor)
        elif date < cursor:
            break
    return streak
```

### Longest streak
Iterate the full sorted completion list, count consecutive runs, track the maximum.

```python
def longest_streak(completions: list[str]) -> int:
    dates = sorted(set(completions))
    if not dates:
        return 0

    longest = current = 1
    for i in range(1, len(dates)):
        if days_between(dates[i - 1], dates[i]) == 1:
            current += 1
            longest = max(longest, current)
        else:
            current = 1
    return longest
```

---

## REST API Endpoints

| Method | Route                              | Description                          |
|--------|------------------------------------|--------------------------------------|
| GET    | `/api/habits`                      | List all habits with today's status  |
| POST   | `/api/habits`                      | Create a new habit                   |
| PUT    | `/api/habits/<id>`                 | Update habit name/description/color  |
| DELETE | `/api/habits/<id>`                 | Delete habit and all its completions |
| POST   | `/api/habits/<id>/complete`        | Log completion for today             |
| DELETE | `/api/habits/<id>/complete`        | Remove today's completion (undo)     |
| GET    | `/api/habits/<id>/stats`           | Return streaks + full history        |

All endpoints return JSON. The frontend communicates entirely via fetch() calls after
the initial page load — no full-page reloads after setup.

---

## Frontend Pages

### `/` — Today View
- Header with today's date
- One card per habit showing: name, color indicator, current streak, checkbox for today
- Clicking the checkbox calls `POST /api/habits/<id>/complete` or the DELETE to undo
- Button to open the Add Habit modal
- Click a habit card to open the detail view

### Habit Detail (modal or `/habits/<id>`)
- Name, description, color
- Current streak and longest streak displayed prominently
- Completion history: a simple list of logged dates, or a 7-column weekly grid
- Edit and Delete buttons

### Add / Edit Habit (modal)
- Name field (required), description (optional), color picker (optional)
- Submit calls POST or PUT

---

## Implementation Phases

### Phase 1 — Backend foundation (2-3 days)
- Set up Flask project structure
- Create `database.py` with schema creation and connection helper
- Implement `GET /api/habits` and `POST /api/habits`
- Test with curl or Postman

### Phase 2 — Completion logging (2 days)
- Implement `POST` and `DELETE` `/api/habits/<id>/complete`
- Write `current_streak()` and `longest_streak()` in a `streaks.py` module
- Implement `GET /api/habits/<id>/stats`

### Phase 3 — pytest suite (1 day)
- Unit tests for `current_streak()` and `longest_streak()` covering:
  - Empty history
  - Single entry
  - Consecutive days
  - Gap in the middle (broken streak)
  - Today not yet logged but yesterday was (streak still alive)
- Integration tests for the API endpoints

### Phase 4 — Frontend: Today View (2-3 days)
- Static HTML shell served by Flask
- Fetch habits on load, render cards dynamically
- Wire up checkbox toggle with optimistic UI update

### Phase 5 — Frontend: Habit Detail (1-2 days)
- Streak stats display
- Completion history list or grid
- Edit and delete functionality

### Phase 6 — Polish (1-2 days)
- Error states (empty state when no habits exist)
- Responsive layout
- Color tag styling on cards
- Final cleanup and code review

---

## Project Structure

```
habit-tracker/
├── app.py               # Flask app factory and route registration
├── database.py          # Schema creation, get_db() helper
├── streaks.py           # current_streak() and longest_streak() — pure functions
├── routes/
│   ├── habits.py        # CRUD endpoints
│   └── completions.py   # Complete/uncomplete endpoints
├── templates/
│   └── index.html       # Shell HTML (all rendering done by JS)
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js       # All frontend logic
├── tests/
│   ├── test_streaks.py  # Unit tests for streak algorithm
│   └── test_api.py      # Integration tests for endpoints
└── habits.db            # SQLite database (git-ignored)
```

---

## What to Write About on the Portfolio Page

- **The streak algorithm**: why naive "count completions" doesn't work — you need to walk
  backwards through consecutive days. Edge case: the streak shouldn't break just because
  the user hasn't logged today yet.
- **Schema design**: the `UNIQUE(habit_id, completed_date)` constraint enforcing the
  business rule at the database level rather than in application code.
- **Pure function design**: `streaks.py` takes a list of date strings and returns an integer —
  no database calls inside, which makes it trivially testable.
- **Frontend without a framework**: same lesson as StudySync — understanding what fetch(),
  DOM manipulation, and event listeners actually do before reaching for React.

---

## Differentiator from StudySync

Both use Flask + SQLite + vanilla JS. The distinction for the portfolio:

| Habit Tracker (Junior)          | StudySync (Early Senior)                         |
|---------------------------------|--------------------------------------------------|
| Simple streak algorithm         | Multi-variable priority scheduling algorithm     |
| 2 tables, straightforward joins | 2 tables, algorithm reads across both            |
| No auth, no deployment          | No auth, no deployment                           |
| ~7 endpoints                    | ~9 endpoints                                     |
| One view (today) + detail modal | Two distinct views (calendar + schedule)         |

The growth is clear — same stack, meaningfully more complex problem-solving.
