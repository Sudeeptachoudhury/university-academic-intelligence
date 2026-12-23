import json, math, random, re
from datetime import date, timedelta
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from analytics import analyze, marks_df
from auth import CURRENT_USER, owned_student
from models import Attempt, AnalysisSnapshot, CardProgress, Mark, Question, QuestionNote, SessionLocal, Student, TopicSkill
from progress import refresh_progress, weak_overview

router = APIRouter()
LABELS = {1: "Very easy", 2: "Easy", 3: "Medium", 4: "Hard", 5: "Expert"}
GENERAL = [2, 3, 3, 4, 2, 3, 1, 4, 3, 5]  # difficulty spread for a topic's FIRST test
INTERVALS = {1: 0, 2: 1, 3: 3, 4: 7, 5: 14}  # Leitner box -> days until next review


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def student_of(db, sid):
    return owned_student(db, sid)


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def level_name(s):
    return "Beginner" if s < 1.8 else "Basic" if s < 2.6 else "Intermediate" if s < 3.4 else "Advanced" if s < 4.2 else "Expert"


def skill_row(db, sid, subj, topic):
    r = db.query(TopicSkill).filter_by(student_id=sid, subject_name=subj, topic_name=topic).first()
    if not r:
        r = TopicSkill(student_id=sid, subject_name=subj, topic_name=topic, skill=3.0, tests=0); db.add(r); db.flush()
    return r


def targets_for(sk, k):
    if sk.tests == 0:  # first test: general rating, mixed difficulty
        return (GENERAL * 3)[:k] if k > len(GENERAL) else random.sample(GENERAL, k)
    base = min(5, max(1, round(sk.skill))); t = [base] * max(1, round(k * .6)); i = 0
    while len(t) < k:  # tailored: mostly at the user's level, some stretch and some easier
        t.append(min(5, base + 1) if i % 2 == 0 else max(1, base - 1)); i += 1
    return t[:k]


def pick(pool, targets):
    out, left = [], list(pool)
    for tg in targets:
        if not left:
            break
        random.shuffle(left); left.sort(key=lambda q: abs((q.difficulty or 3) - tg)); out.append(left.pop(0))
    return out


def public(q):
    d = q.difficulty or 3; qt = q.qtype or "mcq"
    x = {"id": q.id, "topic": q.topic_name, "type": qt, "difficulty": d, "label": LABELS[d], "text": q.text}
    if qt == "mcq":
        x["options"] = {"A": q.option_a, "B": q.option_b, "C": q.option_c, "D": q.option_d}
    elif qt == "match":
        pairs = json.loads(q.extra)["pairs"]; right = [p[1] for p in pairs]; random.shuffle(right)
        x["left"] = [p[0] for p in pairs]; x["right"] = right
    return x


def correct_text(q):
    qt = q.qtype or "mcq"
    if qt == "blank":
        return " / ".join(json.loads(q.extra)["answers"])
    if qt == "match":
        return "; ".join(f"{l} → {r}" for l, r in json.loads(q.extra)["pairs"])
    return f"{q.answer}. {getattr(q, 'option_' + q.answer.lower())}"


def answer_text(q, submitted):
    """Format the student's submitted answer for review screens (mirror of correct_text)."""
    qt = q.qtype or "mcq"
    if qt == "blank":
        text = "" if submitted is None or isinstance(submitted, (dict, list)) else str(submitted).strip()
        return text or "Not answered"
    if qt == "match":
        pairs = json.loads(q.extra)["pairs"]; given = submitted if isinstance(submitted, dict) else {}
        if not any(str(given.get(l) or "").strip() for l, _ in pairs):
            return "Not answered"
        return "; ".join(f"{l} → {str(given.get(l) or '').strip() or '—'}" for l, _ in pairs)
    letter = str(submitted or "").strip().upper()
    if letter in "ABCD" and len(letter) == 1:
        return f"{letter}. {getattr(q, 'option_' + letter.lower())}"
    return "Not answered"


def grade(q, ans):
    qt = q.qtype or "mcq"
    if qt == "blank":
        return 1.0 if norm(ans) in {norm(a) for a in json.loads(q.extra)["answers"]} else 0.0
    if qt == "match":
        pairs = json.loads(q.extra)["pairs"]; given = ans if isinstance(ans, dict) else {}
        return sum(1 for l, r in pairs if given.get(l) == r) / len(pairs)
    return 1.0 if str(ans).upper() == q.answer else 0.0


@router.get("/api/practice/{sid}/{subject_id}")
def practice(sid: int, subject_id: int, topic_id: Optional[int] = None, n: int = 8, db=Depends(get_db)):
    st = student_of(db, sid)
    sub = next((s for s in st.subjects if s.id == subject_id), None)
    if not sub:
        raise HTTPException(404, "Subject not found")
    topics = [t for t in sub.topics if not topic_id or t.id == topic_id]
    pools = {t.name: db.query(Question).filter(Question.subject_name == sub.name, Question.topic_name == t.name, Question.verified.is_(True)).all() for t in topics}
    pools = {k: v for k, v in pools.items() if v}
    n = max(1, min(n, 20)); questions, plan = [], {}
    for i, (tname, pool) in enumerate(pools.items()):
        k = n // len(pools) + (1 if i < n % len(pools) else 0)
        if not k:
            continue
        sk = skill_row(db, sid, sub.name, tname)
        plan[tname] = {"mode": "general" if sk.tests == 0 else "adaptive", "level": level_name(sk.skill), "skill": round(sk.skill, 1)}
        questions += pick(pool, targets_for(sk, k))
    db.commit(); random.shuffle(questions)
    return {"questions": [public(q) for q in questions], "plan": plan}


class SubmitIn(BaseModel):
    student_id: int
    subject_id: int
    answers: Dict[int, Any]


@router.post("/api/practice/submit")
def submit(p: SubmitIn, db=Depends(get_db)):
    st = student_of(db, p.student_id)
    sub = next((s for s in st.subjects if s.id == p.subject_id), None)
    if not sub:
        raise HTTPException(404, "Subject not found")
    qs = db.query(Question).filter(Question.id.in_(list(p.answers)), Question.verified.is_(True)).all()
    notes = {n.question_id: n.text for n in db.query(QuestionNote).filter(
        QuestionNote.user_id == CURRENT_USER.get(), QuestionNote.question_id.in_([q.id for q in qs]))} if qs else {}
    review, per, levels = [], {}, {}
    for q in qs:
        frac = grade(q, p.answers[q.id]); sk = skill_row(db, st.id, sub.name, q.topic_name)
        levels.setdefault(q.topic_name, {"before": level_name(sk.skill)})
        expected = 1 / (1 + math.exp(-(sk.skill - (q.difficulty or 3))))  # Elo-style update
        db.add(Attempt(student_id=st.id, subject_name=sub.name, topic_name=q.topic_name, question_id=q.id, difficulty=q.difficulty or 3, p_pred=round(expected, 4), correct=frac))
        sk.skill = min(5.0, max(1.0, sk.skill + 0.45 * (frac - expected)))
        sc, cnt = per.get(q.topic_name, (0.0, 0)); per[q.topic_name] = (sc + frac, cnt + 1)
        review.append({"id": q.id, "text": q.text, "type": q.qtype or "mcq", "frac": round(frac, 2), "is_correct": frac == 1.0,
                       "difficulty": q.difficulty or 3, "your_answer": answer_text(q, p.answers[q.id]),
                       "correct": correct_text(q), "explanation": q.explanation, "my_note": notes.get(q.id)})
    tmap = {t.name: t.id for t in sub.topics}
    for tname, (sc, cnt) in per.items():
        sk = skill_row(db, st.id, sub.name, tname); sk.tests = (sk.tests or 0) + 1
        levels[tname].update({"after": level_name(sk.skill), "skill": round(sk.skill, 1)})
        db.add(Mark(student_id=st.id, subject_id=sub.id, topic_id=tmap.get(tname), test_name="Practice Test", score=round(sc, 2), max_score=cnt, taken_on=date.today()))
    db.commit(); refresh_progress(db, st)
    score = round(sum(r["frac"] for r in review), 1)
    return {"score": score, "total": len(review), "review": review, "levels": levels}


@router.get("/api/student/{sid}/weak")
def weak(sid: int, db=Depends(get_db)):
    st = student_of(db, sid); refresh_progress(db, st)
    snaps = db.query(AnalysisSnapshot).filter_by(student_id=sid).order_by(AnalysisSnapshot.taken_on.desc()).limit(30).all()[::-1]
    history = [{"date": str(s.taken_on), "overall": s.overall, "weak_count": s.weak_count,
                "weak": [f'{d["s"]}: {d["t"]} ({d["avg"]}%)' for d in json.loads(s.detail or "[]") if d["band"] == "weak"]} for s in snaps]
    return {"items": weak_overview(db, st), "history": history}


def card(q, band, box):
    qt = q.qtype or "mcq"
    if qt == "match":
        pairs = json.loads(q.extra)["pairs"]; front = "Match: " + " · ".join(p[0] for p in pairs); back = "\n".join(f"{l} → {r}" for l, r in pairs)
    else:
        front = q.text; back = correct_text(q) if qt == "mcq" else json.loads(q.extra)["answers"][0]
    return {"id": q.id, "subject": q.subject_name, "topic": q.topic_name, "band": band, "type": qt, "front": front, "back": back, "why": q.explanation or "", "box": box}


@router.get("/api/flashcards/{sid}")
def flashcards(sid: int, n: int = 12, subject_id: Optional[int] = None, topic_id: Optional[int] = None, db=Depends(get_db)):
    st = student_of(db, sid); a = analyze(marks_df(db, sid), st)
    band = {(t["subject"], t["topic"]): t["band"] for t in a["topics"]}
    names = {(s.name, t.name) for s in st.subjects if not subject_id or s.id == subject_id for t in s.topics if not topic_id or t.id == topic_id}
    qs = [q for q in db.query(Question).filter(Question.verified.is_(True)).all() if (q.subject_name, q.topic_name) in names]
    prog = {p.question_id: p for p in db.query(CardProgress).filter_by(student_id=sid)}
    due = [q for q in qs if q.id not in prog or prog[q.id].due_on <= date.today()]
    weak_q = [q for q in due if band.get((q.subject_name, q.topic_name)) in ("weak", "untested")]
    rest = [q for q in due if q not in weak_q]
    random.shuffle(weak_q); random.shuffle(rest)
    nw = min(len(weak_q), math.ceil(n * .7)) if rest else min(len(weak_q), n)  # ~70% weak topics, ~30% stronger ones
    deck = weak_q[:nw] + rest[:n - nw]
    deck += weak_q[nw:nw + (n - len(deck))]; random.shuffle(deck)
    return {"cards": [card(q, band.get((q.subject_name, q.topic_name), "untested"), prog[q.id].box if q.id in prog else 1) for q in deck],
            "due": len(due), "total": len(qs), "mastered": sum(1 for p in prog.values() if p.box >= 4 and p.question_id in {q.id for q in qs})}


class ReviewIn(BaseModel):
    student_id: int
    question_id: int
    knew: bool


@router.post("/api/flashcards/review")
def review_card(p: ReviewIn, db=Depends(get_db)):
    student_of(db, p.student_id)
    r = db.query(CardProgress).filter_by(student_id=p.student_id, question_id=p.question_id).first() or CardProgress(student_id=p.student_id, question_id=p.question_id, box=1)
    r.box = min(5, (r.box or 1) + 1) if p.knew else 1
    r.due_on = date.today() + timedelta(days=INTERVALS[r.box] if p.knew else 0)
    db.add(r); db.commit()
    return {"box": r.box, "next_review": str(r.due_on)}


@router.get("/api/student/{sid}/model")
def skill_model(sid: int, db=Depends(get_db)):
    """One-parameter logistic (Rasch/IRT) model: P(correct) = sigmoid(topic_skill - question_difficulty).
    The skill is learned online (a stochastic-gradient step on log-loss after every answer).
    Accuracy and Brier score are measured on predictions made BEFORE each answer was seen."""
    st = student_of(db, sid)
    att = db.query(Attempt).filter_by(student_id=sid).all(); n = len(att)
    skills = {(r.subject_name, r.topic_name): r for r in db.query(TopicSkill).filter_by(student_id=sid)}
    topics = []
    for s in st.subjects:
        for t in s.topics:
            ds = [d or 3 for (d,) in db.query(Question.difficulty).filter(Question.subject_name == s.name, Question.topic_name == t.name, Question.verified.is_(True))]
            if not ds:
                continue
            sk = skills.get((s.name, t.name)); skill = sk.skill if sk else 3.0
            topics.append({"subject": s.name, "topic": t.name, "p": round(100 * sum(1 / (1 + math.exp(-(skill - d))) for d in ds) / len(ds)),
                           "tests": sk.tests if sk else 0, "level": level_name(skill)})
    tested = [t for t in topics if t["tests"]]
    return {"attempts": n, "accuracy": round(100 * sum((a.p_pred >= .5) == (a.correct >= .5) for a in att) / n, 1) if n else None,
            "brier": round(sum((a.p_pred - a.correct) ** 2 for a in att) / n, 3) if n else None, "brier_baseline": 0.25,
            "readiness": round(sum(t["p"] for t in tested) / len(tested)) if tested else None, "topics": topics}
