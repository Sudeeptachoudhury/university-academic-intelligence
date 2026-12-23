"""Private per-user question notes: CRUD, privacy, explain + review integration."""
from conftest import make_student, new_user


def _question_id(client, headers):
    st = make_student(client, headers)
    r = client.get(f"/api/practice/{st['id']}/{st['subjects'][0]['id']}?n=5", headers=headers)
    return st, r.json()["questions"][0]["id"]


def test_note_crud_upsert_and_empty_clears(client, user):
    _, qid = _question_id(client, user)
    assert client.get(f"/api/questions/{qid}/note", headers=user).json() == {
        "question_id": qid, "note": None, "updated_at": None}
    r = client.put(f"/api/questions/{qid}/note", headers=user, json={"text": "  my trick  "})
    assert r.status_code == 200 and r.json()["note"] == "my trick" and r.json()["updated_at"]
    # upsert replaces the same note instead of creating a second one
    r = client.put(f"/api/questions/{qid}/note", headers=user, json={"text": "better trick"})
    assert r.json()["note"] == "better trick"
    listed = client.get("/api/notes", headers=user).json()["notes"]
    assert [n["note"] for n in listed if n["question_id"] == qid] == ["better trick"]
    assert listed[0]["question"] and listed[0]["subject"] and listed[0]["topic"]
    # empty text clears
    assert client.put(f"/api/questions/{qid}/note", headers=user,
                      json={"text": "   "}).json()["note"] is None
    assert client.get(f"/api/questions/{qid}/note", headers=user).json()["note"] is None
    # DELETE is idempotent
    client.put(f"/api/questions/{qid}/note", headers=user, json={"text": "again"})
    assert client.delete(f"/api/questions/{qid}/note", headers=user).json()["note"] is None
    assert client.delete(f"/api/questions/{qid}/note", headers=user).status_code == 200


def test_notes_are_private(client, user):
    _, qid = _question_id(client, user)
    client.put(f"/api/questions/{qid}/note", headers=user, json={"text": "secret revision cue"})
    other = new_user(client)
    assert client.get(f"/api/questions/{qid}/note", headers=other).json()["note"] is None
    assert client.get("/api/notes", headers=other).json()["notes"] == []
    # another user writing/deleting only affects their own note
    client.put(f"/api/questions/{qid}/note", headers=other, json={"text": "other note"})
    client.delete(f"/api/questions/{qid}/note", headers=other)
    assert client.get(f"/api/questions/{qid}/note", headers=user).json()["note"] == "secret revision cue"


def test_note_validation_and_404(client, user):
    _, qid = _question_id(client, user)
    assert client.get("/api/questions/999999/note", headers=user).status_code == 404
    assert client.put("/api/questions/999999/note", headers=user, json={"text": "x"}).status_code == 404
    assert client.delete("/api/questions/999999/note", headers=user).status_code == 404
    assert client.put(f"/api/questions/{qid}/note", headers=user,
                      json={"text": "x" * 5001}).status_code == 422
    assert client.put(f"/api/questions/{qid}/note", headers=user,
                      json={"text": "x" * 5000}).status_code == 200
    assert client.get(f"/api/questions/{qid}/note").status_code == 401  # login required


def test_built_in_explanation_includes_my_note(client, user, monkeypatch):
    _, qid = _question_id(client, user)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    before = client.post("/api/explain", headers=user,
                         json={"question_id": qid, "your_answer": "Not answered"}).json()
    assert "Your note:" not in before["explanation"]
    client.put(f"/api/questions/{qid}/note", headers=user, json={"text": "remember the diagram"})
    after = client.post("/api/explain", headers=user,
                        json={"question_id": qid, "your_answer": "Not answered"}).json()
    assert after["source"] == "built-in"
    assert "Your note: remember the diagram" in after["explanation"]


def test_review_payloads_include_my_note(client, user):
    st, qid = _question_id(client, user)
    client.put(f"/api/questions/{qid}/note", headers=user, json={"text": "exam cue"})
    sub = st["subjects"][0]
    r = client.post("/api/practice/submit", headers=user,
                    json={"student_id": st["id"], "subject_id": sub["id"], "answers": {qid: ""}}).json()
    assert r["review"][0]["my_note"] == "exam cue"
    e = client.post("/api/exam/start", headers=user,
                    json={"student_id": st["id"], "subject_id": sub["id"], "n": 5,
                          "minutes": 10, "negative": 0}).json()
    # note whichever exam questions overlap; every review item carries the field
    client.put(f"/api/questions/{e['questions'][0]['id']}/note", headers=user, json={"text": "exam cue"})
    out = client.post(f"/api/exam/{e['exam_id']}/submit", headers=user, json={"answers": {}}).json()
    assert all("my_note" in v for v in out["review"])
    assert out["review"][0]["my_note"] == "exam cue"
