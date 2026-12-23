import os, sys, tempfile, uuid
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"   # must be set before the app is imported
os.environ["SECRET_KEY"] = "test-secret-key-for-pytest-only-0123456789"
os.environ["ADMIN_EMAILS"] = "admin@test.com"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def new_user(client, email=None):
    email = email or f"{uuid.uuid4().hex[:8]}@test.com"
    r = client.post("/api/auth/signup", json={"email": email, "password": "password123"})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


@pytest.fixture()
def user(client):
    return new_user(client)


@pytest.fixture(scope="session")
def admin(client):
    return new_user(client, "admin@test.com")


def make_student(client, headers, target=75):
    cat = client.get("/api/catalog").json()
    r = client.post("/api/student", headers=headers, json={"name": "T", "university": "U", "branch": "CSE", "semester": 5, "target_pct": target,
                                                           "subjects": [{"name": k, "topics": v} for k, v in cat.items()]})
    assert r.status_code == 200, r.text
    return r.json()
