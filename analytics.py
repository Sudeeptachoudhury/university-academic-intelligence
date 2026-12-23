import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from models import Mark, Subject, Topic

WEAK, MODERATE = 60, 75


def band(p):
    return "untested" if p is None else "weak" if p < WEAK else "moderate" if p < MODERATE else "strong"


def marks_df(db, student_id):
    rows = (db.query(Mark, Subject.name, Topic.name)
            .join(Subject, Mark.subject_id == Subject.id)
            .outerjoin(Topic, Mark.topic_id == Topic.id)
            .filter(Mark.student_id == student_id).all())
    return pd.DataFrame([{"id": m.id, "subject": s, "topic": t, "test": m.test_name,
                          "pct": 100 * m.score / m.max_score, "date": m.taken_on} for m, s, t in rows],
                        columns=["id", "subject", "topic", "test", "pct", "date"])


def trend(values):
    """Linear-regression trend: slope per test and predicted next score (ML)."""
    if len(values) < 2:
        return 0.0, values[-1]
    X = np.arange(len(values)).reshape(-1, 1)
    model = LinearRegression().fit(X, values)
    return float(model.coef_[0]), float(np.clip(model.predict([[len(values)]])[0], 0, 100))


def analyze(df, student):
    subjects, topics = [], []
    for s in student.subjects:
        d = df[df.subject == s.name].sort_values(["date", "id"])
        if d.empty:
<<<<<<< HEAD
            subjects.append({"id": s.id, "name": s.name, "avg": None, "tests": 0, "slope": 0, "predicted": None, "band": "untested", "history": []})
=======
            subjects.append({"id": s.id, "name": s.name, "avg": None, "tests": 0, "slope": 0, "predicted": None, "band": "untested"})
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
        else:
            slope, pred = trend(d.pct.tolist())
            avg = float(d.pct.mean())
            subjects.append({"id": s.id, "name": s.name, "avg": round(avg, 1), "tests": len(d),
<<<<<<< HEAD
                             "slope": round(slope, 1), "predicted": round(pred, 1), "band": band(avg),
                             "history": [round(x, 1) for x in d.pct.tolist()]})
=======
                             "slope": round(slope, 1), "predicted": round(pred, 1), "band": band(avg)})
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
        for t in s.topics:
            td = df[(df.subject == s.name) & (df.topic == t.name)]
            avg = None if td.empty else round(float(td.pct.mean()), 1)
            topics.append({"id": t.id, "subject": s.name, "subject_id": s.id, "topic": t.name,
                           "avg": avg, "attempts": len(td), "band": band(avg)})
    order = {"weak": 0, "untested": 1, "moderate": 2, "strong": 3}
    topics.sort(key=lambda x: (order[x["band"]], x["avg"] if x["avg"] is not None else 0))
    subjects.sort(key=lambda x: (order[x["band"]], x["avg"] if x["avg"] is not None else 0))
    return {"subjects": subjects, "topics": topics,
            "weak_subjects": [s["name"] for s in subjects if s["band"] == "weak"],
            "weak_topics": [f'{t["subject"]} - {t["topic"]}' for t in topics if t["band"] == "weak"]}


<<<<<<< HEAD
def study_plan(analysis, weekly_hours, overview=None):
    """Adaptive roadmap: hours follow the remaining gap; improving topics get less, recovered ones get short revision slots."""
    ov = {(o["subject"], o["topic"]): o for o in (overview or [])}
    weights = []
    for t in analysis["topics"]:
        o = ov.get((t["subject"], t["topic"]))
        if t["band"] == "weak":
            w = (100 - t["avg"]) * (1 - 0.5 * (o["progress"] / 100 if o else 0)); focus = o["stage"] if o else "learn"
            note = f"Weak. {o['progress']}% of the way to your goal, stage: {o['stage']}" if o else "Weak. Start with the basics"
        elif t["band"] == "moderate":
            w = (100 - t["avg"]) * 0.6; focus = "practice"; note = "Moderate. Sharpen with practice"
        elif t["band"] == "untested":
            w = 30; focus = "learn"; note = "Not tested yet. Take a practice test"
        elif o and o["status"] in ("recovered", "mastered"):
            w = 12; focus = "revise"; note = "Recovered. Short revision keeps it fresh"
        else:
            continue
        weights.append((t, w, focus, note))
    if not weights:
        return {"weekly_hours": weekly_hours, "sessions": [], "schedule": {}, "note": "All topics are strong. Keep revising with practice tests."}
    total = sum(w for _, w, _, _ in weights)
    sessions = [{"subject": t["subject"], "topic": t["topic"], "priority": t["band"], "focus": f, "note": n,
                 "hours": max(0.5, round(weekly_hours * w / total * 2) / 2)} for t, w, f, n in weights]
=======
def study_plan(analysis, weekly_hours):
    weights = []
    for t in analysis["topics"]:
        if t["band"] == "weak": w = 100 - t["avg"]
        elif t["band"] == "moderate": w = (100 - t["avg"]) * 0.6
        elif t["band"] == "untested": w = 30
        else: continue
        weights.append((t, w))
    if not weights:
        return {"weekly_hours": weekly_hours, "sessions": [], "schedule": {}, "note": "All topics are strong. Keep revising with practice tests."}
    total = sum(w for _, w in weights)
    sessions = [{"subject": t["subject"], "topic": t["topic"], "priority": t["band"],
                 "hours": max(0.5, round(weekly_hours * w / total * 2) / 2)} for t, w in weights]
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    schedule = {d: [] for d in days}
    for i, s in enumerate(sessions):
        schedule[days[i % 6]].append(s)
<<<<<<< HEAD
    schedule["Sun"] = [{"subject": "All", "topic": "Mixed practice test + flashcards", "priority": "review", "focus": "revise", "note": "", "hours": 1.0}]
=======
    schedule["Sun"] = [{"subject": "All", "topic": "Practice test + revision of the week", "priority": "review", "hours": 1.0}]
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    return {"weekly_hours": weekly_hours, "sessions": sessions, "schedule": schedule}
