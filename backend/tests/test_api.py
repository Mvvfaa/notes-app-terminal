"""Automated API tests. They need a running database (see the pipeline file)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import app  # noqa: E402


def logged_in_client():
    client = app.test_client()
    client.post("/api/login", json={"username": "admin", "password": "admin123"})
    return client


def test_health():
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["database"] == "up"


def test_wrong_password_is_rejected():
    response = app.test_client().post(
        "/api/login", json={"username": "admin", "password": "wrong"}
    )
    assert response.status_code == 401


def test_notes_need_login():
    assert app.test_client().get("/api/notes").status_code == 401


def test_add_and_delete_note():
    client = logged_in_client()
    created = client.post(
        "/api/notes", json={"title": "CI", "category": "Study", "content": "test"}
    )
    assert created.status_code == 201
    note_id = created.get_json()["id"]
    assert any(n["id"] == note_id for n in client.get("/api/notes").get_json()["notes"])
    assert client.delete(f"/api/notes/{note_id}").status_code == 200


def test_empty_note_is_rejected():
    response = logged_in_client().post(
        "/api/notes", json={"title": "", "category": "Study", "content": ""}
    )
    assert response.status_code == 400
