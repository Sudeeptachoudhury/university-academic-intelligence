"""Popular CSE catalog + adding subjects to an existing profile."""
from conftest import make_student, new_user


def _subjects_by_name(student):
    return {s["name"].lower(): s for s in student["subjects"]}


def test_popular_subjects_catalog(client, user):
    r = client.get("/api/popular-subjects", headers=user)
    assert r.status_code == 200, r.text
    subjects = r.json()["subjects"]
    assert 14 <= len(subjects) <= 18
    for s in subjects:
        assert s["name"] and 4 <= len(s["topics"]) <= 8
        assert isinstance(s["has_questions"], bool)
        assert s["has_questions"] == bool(s["question_topics"])
    by_name = {s["name"]: s for s in subjects}
    # Bank subjects keep exact bank names/topics so Practice keeps working.
    for name, bank_topic in [("Database Management Systems", "Normalization"),
                             ("Operating Systems", "Deadlocks"),
                             ("Computer Networks", "IP Addressing")]:
        assert by_name[name]["has_questions"] is True
        assert bank_topic in by_name[name]["question_topics"]
    assert by_name["Machine Learning"]["has_questions"] is False
    # Login required, like other /api routes.
    assert client.get("/api/popular-subjects").status_code == 401


def test_add_subjects_merges_and_is_idempotent(client, user):
    st = make_student(client, user)  # DBMS / OS / CN from catalog
    sid = st["id"]
    payload = {"subjects": [
        {"name": "operating systems", "topics": ["Deadlocks", "File Systems", "file systems"]},
        {"name": "Machine Learning", "topics": ["Clustering", "Neural Networks", "clustering"]},
        {"name": "Machine Learning", "topics": ["Model Evaluation"]},
    ]}
    r = client.post(f"/api/student/{sid}/subjects", headers=user, json=payload)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["added_subjects"] == ["Machine Learning"]
    assert body["existing_subjects"] == ["Operating Systems"]
    assert body["added_topics"] == 4  # File Systems + Clustering + Neural Networks + Model Evaluation
    assert body["skipped_topics"] == 1  # Deadlocks already present
    subs = _subjects_by_name(body["student"])
    assert [t["name"] for t in subs["machine learning"]["topics"]] == ["Clustering", "Neural Networks", "Model Evaluation"]
    os_topics = [t["name"] for t in subs["operating systems"]["topics"]]
    assert os_topics.count("Deadlocks") == 1 and "File Systems" in os_topics

    # Idempotent: same payload again adds nothing.
    r2 = client.post(f"/api/student/{sid}/subjects", headers=user, json=payload).json()
    assert r2["added_subject_count"] == 0 and r2["added_topics"] == 0
    assert r2["skipped_topics"] == 5
    assert len(r2["student"]["subjects"]) == len(body["student"]["subjects"])


def test_add_subjects_privacy_and_validation(client, user):
    st = make_student(client, user)
    other = new_user(client)
    payload = {"subjects": [{"name": "Compiler Design", "topics": ["Parsing"]}]}
    # Another user cannot add to (or even see) this profile.
    assert client.post(f"/api/student/{st['id']}/subjects", headers=other, json=payload).status_code == 404
    assert client.post(f"/api/student/{st['id']}/subjects", json=payload).status_code == 401
    # Validation: empty list, blank name, overlong topic, too many subjects.
    assert client.post(f"/api/student/{st['id']}/subjects", headers=user, json={"subjects": []}).status_code == 422
    assert client.post(f"/api/student/{st['id']}/subjects", headers=user,
                       json={"subjects": [{"name": "   ", "topics": []}]}).status_code == 422
    assert client.post(f"/api/student/{st['id']}/subjects", headers=user,
                       json={"subjects": [{"name": "X", "topics": ["t" * 151]}]}).status_code == 422
    assert client.post(f"/api/student/{st['id']}/subjects", headers=user,
                       json={"subjects": [{"name": f"S{i}", "topics": []} for i in range(51)]}).status_code == 422
    # Nothing from the failed/other-user calls leaked into the profile.
    names = {s["name"] for s in client.get(f"/api/student/{st['id']}", headers=user).json()["subjects"]}
    assert "Compiler Design" not in names and "X" not in names


def test_syllabus_subjects_carry_question_badge(client, user):
    r = client.post("/api/syllabus/parse", headers=user,
                    json={"text": "Operating Systems: Deadlocks, Quantum Computing\nAstrology: Charts"})
    assert r.status_code == 200, r.text
    subs = {s["name"]: s for s in r.json()["subjects"]}
    assert subs["Operating Systems"]["has_questions"] is True
    assert subs["Operating Systems"]["question_topics"] == ["Deadlocks"]
    assert subs["Astrology"]["has_questions"] is False
