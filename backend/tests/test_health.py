"""
Minimal smoke tests. Run with: pytest (from backend/, venv activated).
These do NOT call Gemini/Pexels/YouTube (no network/API-key dependency) —
they just verify the app boots and the DB/auth plumbing works.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_root():
    resp = client.get("/")
    assert resp.status_code == 200


def test_login_requires_valid_credentials():
    resp = client.post("/api/auth/login", data={"username": "nope", "password": "nope"})
    assert resp.status_code == 401


def test_protected_route_requires_token():
    resp = client.get("/api/topics")
    assert resp.status_code == 401
