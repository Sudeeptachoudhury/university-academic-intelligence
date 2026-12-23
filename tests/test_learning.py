import json
from conftest import make_student
from features import grade, norm
from models import Question, SessionLocal, TopicSkill


def test_grade_mcq_blank_match():
    mcq = Question(qtype="mcq", answer="B")
    assert grade(mcq, "b") == 1.0 and grade(mcq, "A") == 0.0 and grade(mcq, "") == 0.0
    blank = Question(qtype="blank", extra=json.dumps({"answers": ["2NF", "second normal form"]}))
    assert grade(blank, " 2nf ") == 1.0 and grade(blank, "Second Normal Form") == 1.0 and grade(blank, "3NF") == 0.0
    match = Question(qtype="match", extra=json.dumps({"pairs": [["a", "1"], ["b", "2"], ["c", "3"], ["d", "4"]]}))
    assert grade(match, {"a": "1", "b": "2", "c": "3", "d": "4"}) == 1.0
    assert grade(match, {"a": "1", "b": "2", "c": "x", "d": ""}) == 0.5   # partial credit
    assert grade(match, {}) == 0.0 and grade(match, "garbage") == 0.0


def test_norm_ignores_case_spaces_punctuation():
    assert norm(" Three-Way  Hand shake! ") == "threewayhandshake"


def _answers(questions, right=True):
    out = {}
    with SessionLocal() as db:
        for q in questions:
            Q = db.get(Question, q["id"]); ex = json.loads(Q.extra or "{}")
            truth = Q.answer if q["type"] == "mcq" else ex["answers"][0] if q["type"] == "blank" else dict(ex["pairs"])
            out[q["id"]] = truth if right else ("" if q["type"] != "match" else {})
    return out


def _skills(sid):
    with SessionLocal() as db:
        return {r.topic_name: r for r in db.query(TopicSkill).filter_by(student_id=sid)}


def test_first_test_is_general_then_adaptive(client, user):
    st = make_student(client, user); sid, sub = st["id"], st["subjects"][0]
    r = client.get(f"/api/practice/{sid}/{sub['id']}?n=9", headers=user).json()
    assert {p["mode"] for p in r["plan"].values()} == {"general"}
    assert len({q["difficulty"] for q in r["questions"]}) >= 3           # mixed difficulty on the first test
    client.post("/api/practice/submit", headers=user, json={"student_id": sid, "subject_id": sub["id"], "answers": _answers(r["questions"])})
    r2 = client.get(f"/api/practice/{sid}/{sub['id']}?n=9", headers=user).json()
    assert {p["mode"] for p in r2["plan"].values()} == {"adaptive"}


def test_skill_rises_when_right_and_falls_when_wrong(client, user):
    st = make_student(client, user); sid, sub = st["id"], st["subjects"][0]
    r = client.get(f"/api/practice/{sid}/{sub['id']}?n=9", headers=user).json()
    client.post("/api/practice/submit", headers=user, json={"student_id": sid, "subject_id": sub["id"], "answers": _answers(r["questions"], right=True)})
    assert all(s.skill > 3.0 for s in _skills(sid).values())
    st2 = make_student(client, user); sid2, sub2 = st2["id"], st2["subjects"][0]
    r = client.get(f"/api/practice/{sid2}/{sub2['id']}?n=9", headers=user).json()
    client.post("/api/practice/submit", headers=user, json={"student_id": sid2, "subject_id": sub2["id"], "answers": _answers(r["questions"], right=False)})
    assert all(s.skill < 3.0 for s in _skills(sid2).values())


def test_hard_question_wrong_costs_less_than_easy_question_wrong(client, user):
    st = make_student(client, user); sid, sub = st["id"], st["subjects"][0]
    r = client.get(f"/api/practice/{sid}/{sub['id']}?topic_id={sub['topics'][0]['id']}&n=10", headers=user).json()
    easy = [q for q in r["questions"] if q["difficulty"] <= 2][:1]; hard = [q for q in r["questions"] if q["difficulty"] >= 4][:1]
    assert easy and hard
    client.post("/api/practice/submit", headers=user, json={"student_id": sid, "subject_id": sub["id"], "answers": _answers(easy, right=False)})
    after_easy = _skills(sid)[sub["topics"][0]["name"]].skill
    st2 = make_student(client, user); sid2, sub2 = st2["id"], st2["subjects"][0]
    client.post("/api/practice/submit", headers=user, json={"student_id": sid2, "subject_id": sub2["id"], "answers": _answers(hard, right=False)})
    after_hard = _skills(sid2)[hard[0]["topic"]].skill
    assert after_easy < after_hard < 3.0


def _mark(client, h, st, scores, topic_idx=0):
    sub = st["subjects"][0]
    for sc in scores:
        assert client.post("/api/marks", headers=h, json={"student_id": st["id"], "subject_id": sub["id"], "topic_id": sub["topics"][topic_idx]["id"], "test_name": "T", "score": sc, "max_score": 100}).status_code == 200
    return {i["topic"]: i for i in client.get(f"/api/student/{st['id']}/weak", headers=h).json()["items"]}[sub["topics"][topic_idx]["name"]]


def test_weak_topic_progress_improving(client, user):
    item = _mark(client, user, make_student(client, user), [40, 40, 55, 55])
    assert item["baseline"] == 40.0 and item["latest"] == 55.0
    assert item["progress"] == round(100 * (55 - 40) / (75 - 40))            # 43%
    assert item["status"] == "improving" and item["stage"] == "practice"


def test_weak_topic_mastered_and_recorded_forever(client, user):
    st = make_student(client, user); item = _mark(client, user, st, [40, 40, 80, 80])
    assert item["progress"] == 100 and item["status"] == "mastered" and item["stage"] == "revise"
    mid = client.get(f"/api/student/{st['id']}/marks", headers=user).json()[0]["id"]
    client.delete(f"/api/marks/{mid}?student_id={st['id']}", headers=user)    # deleting a mark must not erase the weak history
    assert any(i["topic"] == item["topic"] for i in client.get(f"/api/student/{st['id']}/weak", headers=user).json()["items"])


def test_never_weak_topic_has_no_record(client, user):
    assert client.get(f"/api/student/{make_student(client, user)['id']}/weak", headers=user).json()["items"] == []


def test_study_plan_gives_less_time_to_improving_topics(client, user):
    st = make_student(client, user); sub = st["subjects"][0]
    for ti, scores in ((0, [30, 30]), (1, [30, 30, 58, 58])):
        for sc in scores:
            client.post("/api/marks", headers=user, json={"student_id": st["id"], "subject_id": sub["id"], "topic_id": sub["topics"][ti]["id"], "test_name": "T", "score": sc, "max_score": 100})
    plan = client.get(f"/api/student/{st['id']}/plan?hours=14", headers=user).json()
    hrs = {s["topic"]: s["hours"] for v in plan["schedule"].values() for s in v}
    assert hrs[sub["topics"][0]["name"]] >= hrs[sub["topics"][1]["name"]]


def test_skill_model_reports_honest_metrics(client, user):
    st = make_student(client, user); sid, sub = st["id"], st["subjects"][0]
    assert client.get(f"/api/student/{sid}/model", headers=user).json()["accuracy"] is None   # no data, no claims
    r = client.get(f"/api/practice/{sid}/{sub['id']}?n=9", headers=user).json()
    client.post("/api/practice/submit", headers=user, json={"student_id": sid, "subject_id": sub["id"], "answers": _answers(r["questions"])})
    m = client.get(f"/api/student/{sid}/model", headers=user).json()
    assert m["attempts"] == 9 and 0 <= m["accuracy"] <= 100 and 0 <= m["brier"] <= 1 and 0 <= m["readiness"] <= 100


def test_flashcards_prioritise_weak_topics_and_spacing(client, user):
    st = make_student(client, user); sub = st["subjects"][0]
    for _ in range(2):
        client.post("/api/marks", headers=user, json={"student_id": st["id"], "subject_id": sub["id"], "topic_id": sub["topics"][0]["id"], "test_name": "T", "score": 20, "max_score": 100})
        client.post("/api/marks", headers=user, json={"student_id": st["id"], "subject_id": sub["id"], "topic_id": sub["topics"][1]["id"], "test_name": "T", "score": 95, "max_score": 100})
    deck = client.get(f"/api/flashcards/{st['id']}?n=10&subject_id={sub['id']}", headers=user).json()["cards"]
    strong = sub["topics"][1]["name"]
    assert sum(c["topic"] == strong for c in deck) <= 3                        # strong topic gets at most ~30% of the deck
    assert sum(c["band"] in ("weak", "untested") for c in deck) >= 7           # weak and untested topics get ~70%
    assert any(c["topic"] == sub["topics"][0]["name"] for c in deck)
    cid = deck[0]["id"]
    assert client.post("/api/flashcards/review", headers=user, json={"student_id": st["id"], "question_id": cid, "knew": True}).json()["box"] == 2
    assert client.post("/api/flashcards/review", headers=user, json={"student_id": st["id"], "question_id": cid, "knew": False}).json()["box"] == 1
