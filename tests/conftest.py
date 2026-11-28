"""Pytest configuration.

Points the app at a fresh temp database *before* it is imported, so the test
suite never touches the real ``data/app.db``.
"""

import os
import sys
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="quizzapp-test-"))
os.environ["SHARED_DB_PATH"] = str(_TMP / "app.db")
os.environ["USERS_DIR"] = str(_TMP / "users")

# Ensure the project root is importable.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def create_user(client):
    """Factory: create (or fetch) a user, returning its id."""

    def _create(username: str, email: str | None = None) -> int:
        r = client.post("/users", json={"username": username, "email": email})
        if r.status_code == 409:
            users = client.get("/users").json()
            return next(u["id"] for u in users if u["username"] == username)
        assert r.status_code == 201, r.text
        return r.json()["id"]

    return _create
