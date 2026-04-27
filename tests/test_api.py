import pytest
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
        assert r.status_code == 200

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
