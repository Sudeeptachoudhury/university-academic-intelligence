import auth
from conftest import make_student, new_user


def test_password_hash_roundtrip():
    h = auth.hash_password("correct horse")
    assert h != "correct horse" and auth.verify_password("correct horse", h) and not auth.verify_password("wrong", h)
    assert auth.hash_password("correct horse") != h  # salted


def test_signup_login_me(client):
    h = new_user(client, "login@test.com")
    assert client.get("/api/auth/me", headers=h).json()["email"] == "login@test.com"
    assert client.post("/api/auth/login", json={"email": "login@test.com", "password": "password123"}).status_code == 200
    assert client.post("/api/auth/login", json={"email": "login@test.com", "password": "nope-nope-nope"}).status_code == 401


def test_signup_validation(client):
    assert client.post("/api/auth/signup", json={"email": "x@test.com", "password": "short"}).status_code == 422
    assert client.post("/api/auth/signup", json={"email": "not-an-email", "password": "password123"}).status_code == 422
    new_user(client, "dup@test.com")
    assert client.post("/api/auth/signup", json={"email": "DUP@test.com", "password": "password123"}).status_code == 409


def test_api_requires_login(client):
    assert client.get("/api/students").status_code == 401
    assert client.get("/api/students", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_users_cannot_see_each_others_data(client):
    a, b = new_user(client), new_user(client)
    sid = make_student(client, a)["id"]
    for path in ("", "/marks", "/analysis", "/plan", "/resources", "/weak", "/dashboard", "/summary", "/model", "/export.csv"):
        assert client.get(f"/api/student/{sid}{path}", headers=b).status_code == 404, path
    assert client.get(f"/api/flashcards/{sid}", headers=b).status_code == 404
    assert client.post("/api/marks", headers=b, json={"student_id": sid, "subject_id": 1, "test_name": "x", "score": 1, "max_score": 2}).status_code == 404
    assert client.delete(f"/api/marks/1?student_id={sid}", headers=b).status_code == 404
    assert client.get(f"/api/student/{sid}", headers=a).status_code == 200
    assert sid not in [s["id"] for s in client.get("/api/students", headers=b).json()]


def test_question_review_is_admin_only(client, admin):
    user = new_user(client)
    q = {"subject_name": "Operating Systems", "topic_name": "Deadlocks", "text": "Review me?", "option_a": "a", "option_b": "b", "option_c": "c", "option_d": "d", "answer": "A"}
    qid = client.post("/api/questions", headers=user, json=q).json()["id"]
    assert client.get("/api/admin/questions/pending", headers=user).status_code == 403
    assert client.post(f"/api/questions/{qid}/verify", headers=user).status_code == 403
    assert qid in [x["id"] for x in client.get("/api/admin/questions/pending", headers=admin).json()]
    assert client.post(f"/api/questions/{qid}/verify", headers=admin).status_code == 200
    assert qid not in [x["id"] for x in client.get("/api/admin/questions/pending", headers=admin).json()]


def test_auth_status_is_public_and_login_screen_files_hide_properly(client):
    assert "has_users" in client.get("/api/auth/status").json()
    css = open("static/style.css").read() if __import__("os").path.exists("static/style.css") else open(__import__("os").path.join(__import__("os").path.dirname(__file__), "..", "static", "style.css")).read()
    assert "[hidden]{display:none!important}" in css   # regression: login overlay stayed visible after login


def test_reset_password_script(client):
    import subprocess, sys, os
    h = new_user(client, "forgot@test.com")
    root = os.path.join(os.path.dirname(__file__), "..")
    r = subprocess.run([sys.executable, "reset_password.py", "forgot@test.com", "BrandNewPass1"], cwd=root, capture_output=True, text=True, env=os.environ)
    assert "Password updated" in r.stdout, r.stderr
    assert client.post("/api/auth/login", json={"email": "forgot@test.com", "password": "BrandNewPass1"}).status_code == 200
    assert client.post("/api/auth/login", json={"email": "forgot@test.com", "password": "password123"}).status_code == 401
