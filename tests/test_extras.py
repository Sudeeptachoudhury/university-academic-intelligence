import json
import extras
from bank_extra import BANK_EXTRA
from conftest import make_student, new_user
from features import correct_text
from models import Question, SessionLocal


def _truth(ids):
    with SessionLocal() as db:
        out = {}
        for qid in ids:
            q = db.get(Question, qid); ex = json.loads(q.extra or "{}"); t = q.qtype or "mcq"
            out[qid] = q.answer if t == "mcq" else ex["answers"][0] if t == "blank" else dict(ex["pairs"])
        return out


def test_draft_questions_are_well_formed():
    n = 0
    for topics in BANK_EXTRA.values():
        for topic, qs in topics.items():
            assert len(qs) == 20, topic
            for kind, d, *r in qs:
                n += 1; assert 1 <= d <= 5
                if kind == "mcq":
                    t, o, a, e = r; assert len(set(o)) == 4 and a in "ABCD" and t
                elif kind == "blank":
                    assert "____" in r[0] and r[1]
                else:
                    assert len(r[0]) == 4 and len({p[0] for p in r[0]}) == 4 and len({p[1] for p in r[0]}) == 4
    assert n == 60


def test_drafts_stay_out_of_tests_until_admin_approves(client, user, admin):
    st = make_student(client, user); sub = st["subjects"][0]
    seen = set()
    for _ in range(6):
        seen |= {q["id"] for q in client.get(f"/api/practice/{st['id']}/{sub['id']}?n=20", headers=user).json()["questions"]}
    with SessionLocal() as db:
        assert not any(db.get(Question, i).source == "draft" for i in seen)
    assert client.post("/api/admin/questions/approve-drafts", headers=user).status_code == 403
    pend = client.get("/api/admin/questions/pending", headers=admin).json()
    assert sum(1 for q in pend if q["draft"]) >= 60
    assert client.post("/api/admin/questions/approve-drafts", headers=admin).json()["approved"] >= 60
    pool = set()
    for _ in range(12):
        pool |= {q["id"] for q in client.get(f"/api/practice/{st['id']}/{sub['id']}?topic_id={sub['topics'][0]['id']}&n=20", headers=user).json()["questions"]}
    assert len(pool) > 10                                                      # bank grew past the original 10 per topic


def test_exam_scoring_negative_marking_and_report(client, user):
    st = make_student(client, user); sid, sub = st["id"], st["subjects"][0]
    e = client.post("/api/exam/start", headers=user, json={"student_id": sid, "subject_id": sub["id"], "n": 6, "minutes": 10, "negative": 0.25}).json()
    ids = [q["id"] for q in e["questions"]]; assert len(ids) == 6 and "answer" not in e["questions"][0]
    truth = _truth(ids)
    wrong = {i: ("" if isinstance(v, dict) else "zzz") for i, v in truth.items()}
    answers = {**{i: truth[i] for i in ids[:3]}, **{i: wrong[i] for i in ids[3:5]}}      # 3 right, 2 wrong, 1 skipped
    for i in ids[3:5]:
        if isinstance(truth[i], dict): answers[i] = {k: "nope" for k in truth[i]}
        elif len(str(truth[i])) == 1: answers[i] = "Z"
    r = client.post(f"/api/exam/{e['exam_id']}/submit", headers=user, json={"answers": answers}).json()
    assert r["max"] == 6 and r["score"] == round(3 - 2 * 0.25, 2) and r["percent"] == round(100 * 2.5 / 6, 1)
    assert all(v["your_answer"] and v["correct"] for v in r["review"])
    assert [v["your_answer"] for v in r["review"] if v["status"] == "skipped"] == ["Not answered"]
    assert all(v["your_answer"] == v["correct"] for v in r["review"] if v["status"] == "correct" and v["type"] in ("mcq", "match"))
    assert all(v["your_answer"] != v["correct"] for v in r["review"] if v["status"] == "wrong")
    assert sum(t["skipped"] for t in r["topics"].values()) == 1 and not r["late"]
    assert client.post(f"/api/exam/{e['exam_id']}/submit", headers=user, json={"answers": {}}).status_code == 409
    assert any(m["test"] == "Exam" for m in client.get(f"/api/student/{sid}/marks", headers=user).json())
    assert client.post(f"/api/exam/{e['exam_id']}/submit", headers=new_user(client), json={"answers": {}}).status_code == 404


def test_exam_all_skipped_scores_zero_not_negative(client, user):
    st = make_student(client, user)
    e = client.post("/api/exam/start", headers=user, json={"student_id": st["id"], "subject_id": st["subjects"][0]["id"], "n": 5, "minutes": 5, "negative": 1}).json()
    r = client.post(f"/api/exam/{e['exam_id']}/submit", headers=user, json={"answers": {}}).json()
    assert r["score"] == 0 and r["percent"] == 0
    assert all(v["your_answer"] == "Not answered" and v["correct"] for v in r["review"])


def test_syllabus_parser():
    text = "Subject: Operating Systems\nUnit 1: Process Scheduling, Deadlocks\nUnit II - Memory Management; Paging\nDatabase Management Systems:\nNormalization, Transactions\nComputer Networks: OSI and TCP/IP, IP Addressing"
    subs = {s["name"]: s["topics"] for s in extras.parse_syllabus(text)}
    assert subs["Operating Systems"] == ["Process Scheduling", "Deadlocks", "Memory Management", "Paging"]
    assert subs["Database Management Systems"] == ["Normalization", "Transactions"]
    assert subs["Computer Networks"] == ["OSI and TCP/IP", "IP Addressing"]


def test_syllabus_endpoints_and_coverage(client, user):
    r = client.post("/api/syllabus/parse", headers=user, json={"text": "Operating Systems: Deadlocks, Quantum Computing"}).json()
    assert r["topics_total"] == 2 and r["topics_with_questions"] == 1 and r["text"] == "Operating Systems: Deadlocks, Quantum Computing"
    up = client.post("/api/syllabus/upload", headers=user, files={"file": ("s.txt", b"Computer Networks: IP Addressing")}).json()
    assert up["subjects"][0]["topics"] == ["IP Addressing"]
    assert client.post("/api/syllabus/upload", headers=user, files={"file": ("bad.pdf", b"not a pdf")}).status_code == 422


def test_explain_built_in_fallback_and_ai_path(client, user, monkeypatch):
    qid = client.get(f"/api/practice/{(st := make_student(client, user))['id']}/{st['subjects'][0]['id']}?n=5", headers=user).json()["questions"][0]["id"]
    with SessionLocal() as db:
        correct = correct_text(db.get(Question, qid))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = client.post("/api/explain", headers=user, json={"question_id": qid, "your_answer": "Not answered"})
    assert r.status_code == 200 and r.json()["source"] == "built-in"
    assert f"Correct answer: {correct}" in r.json()["explanation"] and "skipped" in r.json()["explanation"]
    wrong = client.post("/api/explain", headers=user, json={"question_id": qid, "your_answer": "zzz definitely wrong"}).json()
    assert wrong["source"] == "built-in" and "Your answer was: zzz definitely wrong" in wrong["explanation"]
    assert client.post("/api/explain", headers=user, json={"question_id": 999999}).status_code == 404
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    class Fake:
        status_code = 200
        def json(self): return {"content": [{"type": "text", "text": "Because of X."}]}
    sent = {}
    monkeypatch.setattr(extras.httpx, "post", lambda url, **kw: sent.update(kw) or Fake())
    body = client.post("/api/explain", headers=user, json={"question_id": qid, "your_answer": "B"}).json()
    assert body == {"explanation": "Because of X.", "source": "ai"}
    assert sent["headers"]["x-api-key"] == "test-key" and "Correct answer" in sent["json"]["messages"][0]["content"]
    assert client.post("/api/explain", headers=user, json={"question_id": 999999}).status_code == 404
    assert client.post("/api/explain", headers=user, json={"question_id": qid, "your_answer": "x" * 301}).status_code == 422


def test_answer_text_formatting():
    from types import SimpleNamespace
    from features import answer_text
    mcq = SimpleNamespace(qtype="mcq", answer="B", option_a="Alpha", option_b="Beta", option_c="Gamma", option_d="Delta", extra=None)
    assert answer_text(mcq, "b") == "B. Beta"
    assert answer_text(mcq, "") == answer_text(mcq, None) == answer_text(mcq, "Z") == "Not answered"
    blank = SimpleNamespace(qtype="blank", extra=json.dumps({"answers": ["deadlock"]}))
    assert answer_text(blank, "  livelock ") == "livelock" and answer_text(blank, " ") == "Not answered"
    match = SimpleNamespace(qtype="match", extra=json.dumps({"pairs": [["TCP", "reliable"], ["UDP", "fast"]]}))
    assert answer_text(match, {"TCP": "fast"}) == "TCP → fast; UDP → —"
    assert answer_text(match, {}) == answer_text(match, None) == "Not answered"


def test_review_shows_your_answer_and_correct_answer(client, user):
    st = make_student(client, user); sid, sub = st["id"], st["subjects"][0]
    qs = client.get(f"/api/practice/{sid}/{sub['id']}?n=10", headers=user).json()["questions"]
    truth = _truth([q["id"] for q in qs])
    skipped = client.post("/api/practice/submit", headers=user,
                          json={"student_id": sid, "subject_id": sub["id"], "answers": {q["id"]: ({} if q["type"] == "match" else "") for q in qs}}).json()["review"]
    assert all(v["your_answer"] == "Not answered" and v["correct"] for v in skipped)
    right = client.post("/api/practice/submit", headers=user,
                        json={"student_id": sid, "subject_id": sub["id"], "answers": truth}).json()["review"]
    assert all(v["is_correct"] and v["your_answer"] not in ("", "Not answered") for v in right)
    assert all(v["your_answer"] == v["correct"] for v in right if v["type"] in ("mcq", "match"))
    wrong_mcq = next((v for v in right if v["type"] == "mcq"), None)
    if wrong_mcq:
        bad = "A" if not wrong_mcq["correct"].startswith("A.") else "B"
        rev = client.post("/api/practice/submit", headers=user,
                          json={"student_id": sid, "subject_id": sub["id"], "answers": {wrong_mcq["id"]: bad}}).json()["review"]
        assert rev[0]["your_answer"].startswith(bad + ". ") and rev[0]["your_answer"] != rev[0]["correct"]


def test_insights_find_repeated_mistakes(client, user):
    st = make_student(client, user); sid, sub = st["id"], st["subjects"][0]
    assert client.get(f"/api/student/{sid}/insights", headers=user).json()["attempts"] == 0
    for _ in range(3):
        r = client.get(f"/api/practice/{sid}/{sub['id']}?topic_id={sub['topics'][0]['id']}&n=10", headers=user).json()["questions"]
        client.post("/api/practice/submit", headers=user, json={"student_id": sid, "subject_id": sub["id"], "answers": {q["id"]: ("" if q["type"] != "match" else {}) for q in r}})
    ins = client.get(f"/api/student/{sid}/insights", headers=user).json()
    assert ins["attempts"] >= 30 and ins["repeated_mistakes"] and ins["repeated_mistakes"][0]["misses"] >= 2
    assert all(v["n"] >= 5 for v in ins["by_type"].values())               # no stats from tiny samples


def test_reminders(client, user):
    st = make_student(client, user)
    r = client.get(f"/api/student/{st['id']}/reminders", headers=user).json()
    assert r["due_cards"] > 0 and r["studied_today"] is False
    assert client.get(f"/api/student/{st['id']}/reminders", headers=new_user(client)).status_code == 404


def test_pins_override_resources_admin_only_https_only(client, user, admin):
    st = make_student(client, user); sub = st["subjects"][0]; topic = sub["topics"][0]["name"]
    client.post("/api/marks", headers=user, json={"student_id": st["id"], "subject_id": sub["id"], "topic_id": sub["topics"][0]["id"], "test_name": "T", "score": 10, "max_score": 100})
    pin = {"subject_name": sub["name"], "topic_name": topic, "kind": "video", "title": "My pick", "url": "https://example.com/v"}
    assert client.post("/api/admin/pins", headers=user, json=pin).status_code == 403
    assert client.post("/api/admin/pins", headers=admin, json={**pin, "url": "javascript:alert(1)"}).status_code == 422
    assert client.post("/api/admin/pins", headers=admin, json=pin).status_code == 200
    topics = {t["topic"]: t for t in client.get(f"/api/student/{st['id']}/resources", headers=user).json()["topics"]}
    step = topics[topic]["steps"][0]; assert step["url"] == "https://example.com/v" and "hand-picked" in step["title"]
    for p in client.get("/api/admin/pins", headers=admin).json():
        client.delete(f"/api/admin/pins/{p['id']}", headers=admin)
