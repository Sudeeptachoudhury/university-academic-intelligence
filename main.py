import random
import urllib.parse as up
from datetime import date
from typing import Dict, List, Optional

import os
from datetime import timedelta
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from analytics import analyze, marks_df, study_plan
from models import Base, Mark, Question, SessionLocal, Student, Subject, Topic, engine
from seed import CATALOG, seed_questions

app = FastAPI(title="University Academic Intelligence Platform")
Base.metadata.create_all(engine)
with SessionLocal() as _db:
    seed_questions(_db)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class SubjectIn(BaseModel):
    name: str = Field(min_length=1)
    topics: List[str] = []


class StudentIn(BaseModel):
    name: str = Field(min_length=1)
    university: str = Field(min_length=1)
    branch: str = Field(min_length=1)
    semester: int = Field(ge=1, le=12)
    subjects: List[SubjectIn] = Field(min_length=1)


class MarkIn(BaseModel):
    student_id: int
    subject_id: int
    topic_id: Optional[int] = None
    test_name: str = Field(min_length=1)
    score: float = Field(ge=0)
    max_score: float = Field(gt=0)


class SubmitIn(BaseModel):
    student_id: int
    subject_id: int
    answers: Dict[int, str]  # question_id -> "A".."D"


def get_student(db, sid):
    s = db.get(Student, sid)
    if not s:
        raise HTTPException(404, "Student not found")
    return s


@app.get("/api/catalog")
def catalog():
    return {s: list(t.keys()) for s, t in CATALOG.items()}


@app.post("/api/student")
def create_student(p: StudentIn, db=Depends(get_db)):
    st = Student(name=p.name, university=p.university, branch=p.branch, semester=p.semester)
    for sub in p.subjects:
        st.subjects.append(Subject(name=sub.name, topics=[Topic(name=t) for t in sub.topics if t.strip()]))
    db.add(st); db.commit()
    return get_student_out(st)


def get_student_out(st):
    return {"id": st.id, "name": st.name, "university": st.university, "branch": st.branch, "semester": st.semester,
            "subjects": [{"id": s.id, "name": s.name, "topics": [{"id": t.id, "name": t.name} for t in s.topics]} for s in st.subjects]}


@app.get("/api/student/{sid}")
def read_student(sid: int, db=Depends(get_db)):
    return get_student_out(get_student(db, sid))


@app.post("/api/marks")
def add_mark(p: MarkIn, db=Depends(get_db)):
    if p.score > p.max_score:
        raise HTTPException(422, "Score cannot exceed max score")
    st = get_student(db, p.student_id)
    sub = next((s for s in st.subjects if s.id == p.subject_id), None)
    if not sub:
        raise HTTPException(422, "Subject does not belong to this student")
    if p.topic_id and p.topic_id not in [t.id for t in sub.topics]:
        raise HTTPException(422, "Topic does not belong to this subject")
    db.add(Mark(**p.model_dump(), taken_on=date.today())); db.commit()
    return {"ok": True}


@app.get("/api/student/{sid}/marks")
def list_marks(sid: int, db=Depends(get_db)):
    df = marks_df(db, sid)
    return [{**r, "date": str(r["date"]), "pct": round(r["pct"], 1)} for r in df.sort_values("id", ascending=False).to_dict("records")]


@app.get("/api/student/{sid}/analysis")
def analysis(sid: int, db=Depends(get_db)):
    return analyze(marks_df(db, sid), get_student(db, sid))


@app.get("/api/student/{sid}/plan")
def plan(sid: int, hours: float = 14, db=Depends(get_db)):
    return study_plan(analyze(marks_df(db, sid), get_student(db, sid)), hours)


@app.get("/api/student/{sid}/resources")
def resources(sid: int, db=Depends(get_db)):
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
    m = db.get(Mark, mark_id)
    if not m or m.student_id != student_id:
        raise HTTPException(404, "Mark not found")
    db.delete(m); db.commit()
    return {"ok": True}


@app.get("/api/student/{sid}/export.csv")
def export_csv(sid: int, db=Depends(get_db)):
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
def verify_question(qid: int, key: str, db=Depends(get_db)):
    if key != ADMIN_KEY:
        raise HTTPException(403, "Invalid admin key")
    q = db.get(Question, qid)
    if not q:
        raise HTTPException(404, "Question not found")
    q.verified = True; db.commit()
    return {"ok": True}


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    return FileResponse("static/index.html")
