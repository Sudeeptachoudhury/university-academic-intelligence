import random
import urllib.parse as up
<<<<<<< HEAD
import csv, io
from datetime import date, timedelta
=======
from datetime import date
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
from typing import Dict, List, Optional

import os
from datetime import timedelta
from fastapi import Depends, FastAPI, HTTPException, Response
<<<<<<< HEAD
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from pydantic import BaseModel, Field

from analytics import analyze, marks_df, study_plan
from models import Base, Mark, Question, SessionLocal, Student, StudySession, Subject, Topic, CardProgress, Pin, engine, migrate_schema
from resources import subject_path, topic_pack
from progress import refresh_progress, weak_overview
from features import router as features_router
from extras import router as extras_router
from seed import CATALOG, seed_questions
from subjects_catalog import popular_subjects
from auth import CURRENT_USER, admin_user, auth_dep, owned_student, router as auth_router
from dbinit import init_db

app = FastAPI(title="University Academic Intelligence Platform", dependencies=[Depends(auth_dep)])
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
init_db()  # Alembic migrations
=======
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from analytics import analyze, marks_df, study_plan
from models import Base, Mark, Question, SessionLocal, Student, Subject, Topic, engine
from seed import CATALOG, seed_questions

app = FastAPI(title="University Academic Intelligence Platform")
Base.metadata.create_all(engine)
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
with SessionLocal() as _db:
    seed_questions(_db)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class SubjectIn(BaseModel):
<<<<<<< HEAD
    name: str = Field(min_length=1, max_length=150)
    topics: List[str] = Field(default=[], max_length=60)


class AddSubjectsIn(BaseModel):
    subjects: List[SubjectIn] = Field(min_length=1, max_length=50)
=======
    name: str = Field(min_length=1)
    topics: List[str] = []
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1


class StudentIn(BaseModel):
    name: str = Field(min_length=1)
    university: str = Field(min_length=1)
    branch: str = Field(min_length=1)
    semester: int = Field(ge=1, le=12)
<<<<<<< HEAD
    target_pct: float = Field(default=75, ge=1, le=100)
    exam_date: Optional[date] = None
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    subjects: List[SubjectIn] = Field(min_length=1)


class MarkIn(BaseModel):
    student_id: int
    subject_id: int
    topic_id: Optional[int] = None
    test_name: str = Field(min_length=1)
    score: float = Field(ge=0)
    max_score: float = Field(gt=0)
<<<<<<< HEAD
    taken_on: Optional[date] = None  # defaults to today; lets users backfill older tests
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1


class SubmitIn(BaseModel):
    student_id: int
    subject_id: int
    answers: Dict[int, str]  # question_id -> "A".."D"


def get_student(db, sid):
<<<<<<< HEAD
    return owned_student(db, sid)  # only the logged-in owner may read or change a profile
=======
    s = db.get(Student, sid)
    if not s:
        raise HTTPException(404, "Student not found")
    return s
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1


@app.get("/api/catalog")
def catalog():
    return {s: list(t.keys()) for s, t in CATALOG.items()}


<<<<<<< HEAD
@app.get("/api/popular-subjects")
def popular_cse_subjects():
    """Popular CSE subjects for one-click adding (login required, like other /api routes)."""
    return popular_subjects()


@app.post("/api/student")
def create_student(p: StudentIn, db=Depends(get_db)):
    st = Student(name=p.name, university=p.university, branch=p.branch, semester=p.semester, target_pct=p.target_pct, exam_date=p.exam_date, user_id=CURRENT_USER.get())
=======
@app.post("/api/student")
def create_student(p: StudentIn, db=Depends(get_db)):
    st = Student(name=p.name, university=p.university, branch=p.branch, semester=p.semester)
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    for sub in p.subjects:
        st.subjects.append(Subject(name=sub.name, topics=[Topic(name=t) for t in sub.topics if t.strip()]))
    db.add(st); db.commit()
    return get_student_out(st)


def get_student_out(st):
    return {"id": st.id, "name": st.name, "university": st.university, "branch": st.branch, "semester": st.semester,
<<<<<<< HEAD
            "target_pct": st.target_pct, "exam_date": str(st.exam_date) if st.exam_date else None,
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
            "subjects": [{"id": s.id, "name": s.name, "topics": [{"id": t.id, "name": t.name} for t in s.topics]} for s in st.subjects]}


@app.get("/api/student/{sid}")
def read_student(sid: int, db=Depends(get_db)):
    return get_student_out(get_student(db, sid))


<<<<<<< HEAD
@app.post("/api/student/{sid}/subjects")
def add_subjects(sid: int, p: AddSubjectsIn, db=Depends(get_db)):
    """Merge subjects/topics into an existing profile (owner only).

    Existing subjects (case-insensitive name match) gain only new topics;
    new subjects are created. Fully idempotent: re-adding the same payload
    adds nothing and reports everything as skipped.
    """
    st = get_student(db, sid)  # 404 for other users' profiles
    by_name = {s.name.strip().lower(): s for s in st.subjects}
    added_subjects, existing_subjects = [], []
    added_topics = skipped_topics = 0
    for sub in p.subjects:
        name = sub.name.strip()
        if not name:
            raise HTTPException(422, "Subject name cannot be blank")
        topics, seen = [], set()
        for raw in sub.topics:
            topic = raw.strip()
            if len(topic) > 150:
                raise HTTPException(422, "Topic names must be 150 characters or fewer")
            if topic and topic.lower() not in seen:
                seen.add(topic.lower()); topics.append(topic)
        target = by_name.get(name.lower())
        if target is None:
            target = Subject(name=name)
            st.subjects.append(target)
            by_name[name.lower()] = target
            added_subjects.append(name)
        elif target.name not in existing_subjects and target.name not in added_subjects:
            existing_subjects.append(target.name)
        have = {t.name.strip().lower() for t in target.topics}
        for topic in topics:
            if topic.lower() in have:
                skipped_topics += 1
            else:
                target.topics.append(Topic(name=topic))
                have.add(topic.lower()); added_topics += 1
    db.commit(); db.refresh(st)
    return {"student": get_student_out(st),
            "added_subjects": added_subjects, "existing_subjects": existing_subjects,
            "added_subject_count": len(added_subjects), "added_topics": added_topics,
            "skipped_topics": skipped_topics}


=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
@app.post("/api/marks")
def add_mark(p: MarkIn, db=Depends(get_db)):
    if p.score > p.max_score:
        raise HTTPException(422, "Score cannot exceed max score")
<<<<<<< HEAD
    if p.taken_on and p.taken_on > date.today():
        raise HTTPException(422, "Test date cannot be in the future")
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    st = get_student(db, p.student_id)
    sub = next((s for s in st.subjects if s.id == p.subject_id), None)
    if not sub:
        raise HTTPException(422, "Subject does not belong to this student")
    if p.topic_id and p.topic_id not in [t.id for t in sub.topics]:
        raise HTTPException(422, "Topic does not belong to this subject")
<<<<<<< HEAD
    db.add(Mark(**p.model_dump(exclude={"taken_on"}), taken_on=p.taken_on or date.today())); db.commit()
    refresh_progress(db, st)
=======
    db.add(Mark(**p.model_dump(), taken_on=date.today())); db.commit()
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    return {"ok": True}


@app.get("/api/student/{sid}/marks")
def list_marks(sid: int, db=Depends(get_db)):
<<<<<<< HEAD
    get_student(db, sid)
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    df = marks_df(db, sid)
    return [{**r, "date": str(r["date"]), "pct": round(r["pct"], 1)} for r in df.sort_values("id", ascending=False).to_dict("records")]


@app.get("/api/student/{sid}/analysis")
def analysis(sid: int, db=Depends(get_db)):
    return analyze(marks_df(db, sid), get_student(db, sid))


@app.get("/api/student/{sid}/plan")
def plan(sid: int, hours: float = 14, db=Depends(get_db)):
<<<<<<< HEAD
    st = get_student(db, sid); an = analyze(marks_df(db, sid), st)
    return study_plan(an, hours, weak_overview(db, st, an))
=======
    return study_plan(analyze(marks_df(db, sid), get_student(db, sid)), hours)
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1


@app.get("/api/student/{sid}/resources")
def resources(sid: int, db=Depends(get_db)):
<<<<<<< HEAD
    st = get_student(db, sid)
    a = analyze(marks_df(db, sid), st)
    pins = {(p.kind, p.subject_name.lower(), p.topic_name.lower()): p for p in db.query(Pin)}
    return {"topics": [topic_pack(t["subject"], t["topic"], t["band"], pins) for t in a["topics"] if t["band"] != "strong"][:12],
            "paths": [{"subject": s.name, "path": subject_path(s.name)} for s in st.subjects]}


=======
    a = analyze(marks_df(db, sid), get_student(db, sid))
    q = up.quote_plus
    out = []
    for t in a["topics"]:
        if t["band"] == "strong":
            continue
        level = "basics explained" if t["band"] in ("weak", "untested") else "solved problems"
        key = f'{t["topic"]} {t["subject"]}'
        out.append({"subject": t["subject"], "topic": t["topic"], "band": t["band"], "links": [
            {"title": f'Video: {t["topic"]} ({level})', "kind": "video", "url": f"https://www.youtube.com/results?search_query={q(key + ' ' + level)}"},
            {"title": f'Notes: {t["topic"]}', "kind": "article", "url": f"https://www.google.com/search?q={q('site:geeksforgeeks.org ' + key)}"},
            {"title": f'NPTEL lectures: {t["subject"]}', "kind": "course", "url": f"https://www.youtube.com/results?search_query={q('NPTEL ' + t['subject'])}"}]})
    return out


@app.get("/api/practice/{sid}/{subject_id}")
def practice(sid: int, subject_id: int, topic_id: Optional[int] = None, n: int = 5, db=Depends(get_db)):
    st = get_student(db, sid)
    sub = next((s for s in st.subjects if s.id == subject_id), None)
    if not sub:
        raise HTTPException(404, "Subject not found")
    q = db.query(Question).filter(Question.subject_name == sub.name, Question.verified.is_(True))
    if topic_id:
        topic = next((t for t in sub.topics if t.id == topic_id), None)
        q = q.filter(Question.topic_name == (topic.name if topic else ""))
    rows = q.all()
    random.shuffle(rows)
    return [{"id": r.id, "topic": r.topic_name, "text": r.text,
             "options": {"A": r.option_a, "B": r.option_b, "C": r.option_c, "D": r.option_d}} for r in rows[:n]]


@app.post("/api/practice/submit")
def submit(p: SubmitIn, db=Depends(get_db)):
    st = get_student(db, p.student_id)
    sub = next((s for s in st.subjects if s.id == p.subject_id), None)
    if not sub:
        raise HTTPException(404, "Subject not found")
    qs = db.query(Question).filter(Question.id.in_(list(p.answers)), Question.verified.is_(True)).all()
    review, per_topic = [], {}
    for q in qs:
        ok = p.answers[q.id].upper() == q.answer
        c, n = per_topic.get(q.topic_name, (0, 0))
        per_topic[q.topic_name] = (c + ok, n + 1)
        review.append({"id": q.id, "text": q.text, "your": p.answers[q.id].upper(), "correct": q.answer, "is_correct": ok, "explanation": q.explanation})
    tmap = {t.name: t.id for t in sub.topics}
    for tname, (c, n) in per_topic.items():  # feed results back into analytics
        db.add(Mark(student_id=st.id, subject_id=sub.id, topic_id=tmap.get(tname), test_name="Practice Test",
                    score=c, max_score=n, taken_on=date.today()))
    db.commit()
    score = sum(r["is_correct"] for r in review)
    return {"score": score, "total": len(review), "review": review}


ADMIN_KEY = os.getenv("ADMIN_KEY", "admin123")  # required to mark questions as verified
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1


class QuestionIn(BaseModel):
    subject_name: str
    topic_name: str
    text: str
    option_a: str; option_b: str; option_c: str; option_d: str
    answer: str = Field(pattern="^[A-Da-d]$")
    explanation: str = ""


@app.get("/api/student/{sid}/summary")
def summary(sid: int, db=Depends(get_db)):
    st = get_student(db, sid)
    df = marks_df(db, sid)
    a = analyze(df, st)
    if df.empty:
        return {"overall": None, "tests": 0, "weak": 0, "streak": 0, "timeline": [], "focus": None}
    timeline = [{"date": str(d), "avg": round(float(v), 1)} for d, v in df.groupby("date").pct.mean().sort_index().items()]
    days, streak, d = set(df.date), 0, date.today()
    while d in days:
        streak += 1; d -= timedelta(days=1)
    return {"overall": round(float(df.pct.mean()), 1), "tests": len(df), "weak": len(a["weak_topics"]),
            "streak": streak, "timeline": timeline, "focus": a["weak_topics"][0] if a["weak_topics"] else None}


@app.delete("/api/marks/{mark_id}")
def delete_mark(mark_id: int, student_id: int, db=Depends(get_db)):
<<<<<<< HEAD
    get_student(db, student_id)
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    m = db.get(Mark, mark_id)
    if not m or m.student_id != student_id:
        raise HTTPException(404, "Mark not found")
    db.delete(m); db.commit()
    return {"ok": True}


@app.get("/api/student/{sid}/export.csv")
def export_csv(sid: int, db=Depends(get_db)):
<<<<<<< HEAD
    get_student(db, sid)
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    df = marks_df(db, sid).drop(columns=["id"])
    return Response(df.to_csv(index=False), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=marks.csv"})


@app.post("/api/questions")
def add_question(p: QuestionIn, db=Depends(get_db)):
    q = Question(**{**p.model_dump(), "answer": p.answer.upper()}, verified=False)
    db.add(q); db.commit()
    return {"id": q.id, "verified": False}


@app.get("/api/questions")
def list_questions(subject_name: str, db=Depends(get_db)):
    rows = db.query(Question).filter(Question.subject_name == subject_name).order_by(Question.id.desc()).all()
    return [{"id": r.id, "topic": r.topic_name, "text": r.text, "verified": bool(r.verified)} for r in rows]


@app.post("/api/questions/{qid}/verify")
<<<<<<< HEAD
def verify_question(qid: int, db=Depends(get_db), admin=Depends(admin_user)):
=======
def verify_question(qid: int, key: str, db=Depends(get_db)):
    if key != ADMIN_KEY:
        raise HTTPException(403, "Invalid admin key")
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    q = db.get(Question, qid)
    if not q:
        raise HTTPException(404, "Question not found")
    q.verified = True; db.commit()
    return {"ok": True}


<<<<<<< HEAD
class StudyIn(BaseModel):
    student_id: int
    subject_name: str
    topic_name: Optional[str] = None
    hours: float = Field(gt=0, le=24)


class GoalIn(BaseModel):
    target_pct: float = Field(ge=1, le=100)
    exam_date: Optional[date] = None


@app.get("/api/students")
def students(db=Depends(get_db)):
    return [{"id": s.id, "name": s.name, "branch": s.branch, "semester": s.semester} for s in db.query(Student).filter(Student.user_id == CURRENT_USER.get())]


@app.put("/api/student/{sid}/goal")
def set_goal(sid: int, p: GoalIn, db=Depends(get_db)):
    st = get_student(db, sid); st.target_pct, st.exam_date = p.target_pct, p.exam_date; db.commit()
    return {"ok": True}


@app.post("/api/study")
def log_study(p: StudyIn, db=Depends(get_db)):
    get_student(db, p.student_id)
    db.add(StudySession(student_id=p.student_id, subject_name=p.subject_name, topic_name=p.topic_name, hours=p.hours, done_on=date.today()))
    db.commit(); return {"ok": True}


BADGES = [("first", "First steps", "🚀"), ("five", "5 tests logged", "📝"), ("streak3", "3-day streak", "🔥"), ("streak7", "7-day streak", "⚡"),
          ("practice", "Practice pro", "🎯"), ("study10", "10 study hours", "📚"), ("rising", "On the rise", "📈")]


def streak_of(days):
    d = date.today()
    if d not in days:
        d -= timedelta(days=1)
    n = 0
    while d in days:
        n += 1; d -= timedelta(days=1)
    return n


@app.get("/api/student/{sid}/dashboard")
def dashboard(sid: int, db=Depends(get_db)):
    st = get_student(db, sid); df = marks_df(db, sid); a = analyze(df, st)
    ss = db.query(StudySession).filter_by(student_id=sid).all()
    streak = streak_of(set(df.date.tolist()) | {x.done_on for x in ss})
    prac = int((df.test == "Practice Test").sum()) if len(df) else 0
    hours = sum(x.hours for x in ss); week = sum(x.hours for x in ss if (date.today() - x.done_on).days < 7)
    xp = int(len(df) * 10 + prac * 15 + hours * 20 + db.query(CardProgress).filter_by(student_id=sid).count() * 3)
    rated = [s["avg"] for s in a["subjects"] if s["avg"] is not None]
    overall = round(sum(rated) / len(rated), 1) if rated else None
    earned = {"first": len(df) >= 1, "five": len(df) >= 5, "streak3": streak >= 3, "streak7": streak >= 7,
              "practice": prac >= 3, "study10": hours >= 10, "rising": any(s["slope"] > 3 for s in a["subjects"])}
    weak = [t for t in a["topics"] if t["band"] == "weak"]; untested = [t for t in a["topics"] if t["band"] == "untested"]
    if weak:
        nxt = {"text": f"Fix your weakest topic: {weak[0]['topic']} ({weak[0]['subject']})", "go": "resources"}
    elif untested:
        nxt = {"text": f"Take a practice test on {untested[0]['topic']} to measure where you stand", "go": "practice"}
    else:
        nxt = {"text": "You're in great shape. Keep revising with mixed practice tests.", "go": "practice"}
    return {"overall": overall, "target": st.target_pct, "gap": None if overall is None else round(st.target_pct - overall, 1),
            "days_left": (st.exam_date - date.today()).days if st.exam_date else None, "streak": streak, "xp": xp,
            "level": xp // 100 + 1, "xp_into": xp % 100, "hours_week": round(week, 1), "tests": len(df),
            "weak_count": len(weak), "next": nxt, "subjects": a["subjects"],
            "badges": [{"label": l, "icon": i, "earned": earned[k]} for k, l, i in BADGES]}


@app.middleware("http")
async def no_cache(request, call_next):
    resp = await call_next(request)
    if not request.url.path.startswith("/api"):
        resp.headers["Cache-Control"] = "no-store"  # always serve the latest UI files
    return resp


@app.get("/api/admin/questions/pending")
def pending_questions(db=Depends(get_db), admin=Depends(admin_user)):
    rows = db.query(Question).filter(Question.verified.is_(False)).order_by(Question.id).limit(200).all()
    return [{"id": r.id, "subject": r.subject_name, "topic": r.topic_name, "type": r.qtype or "mcq", "difficulty": r.difficulty or 3, "text": r.text,
             "options": [r.option_a, r.option_b, r.option_c, r.option_d] if (r.qtype or "mcq") == "mcq" else None, "answer": r.answer, "extra": r.extra,
             "explanation": r.explanation, "draft": r.source == "draft"} for r in rows]


@app.delete("/api/admin/questions/{qid}")
def reject_question(qid: int, db=Depends(get_db), admin=Depends(admin_user)):
    q = db.get(Question, qid)
    if not q or q.verified:
        raise HTTPException(404, "Pending question not found")
    db.delete(q); db.commit()
    return {"ok": True}


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(features_router)
app.include_router(extras_router)
app.mount("/static", StaticFiles(directory="static"), name="static")  # legacy vanilla UI, kept as fallback

_FRONTEND_DIST = Path(__file__).parent / "frontend" / "dist"
if (_FRONTEND_DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=_FRONTEND_DIST / "assets"), name="frontend-assets")
=======
app.mount("/static", StaticFiles(directory="static"), name="static")
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1


@app.get("/")
def index():
<<<<<<< HEAD
    built = _FRONTEND_DIST / "index.html"
    return FileResponse(built if built.is_file() else "static/index.html")
=======
    return FileResponse("static/index.html")
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
