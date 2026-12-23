import json
from datetime import date
from analytics import WEAK, analyze, marks_df
from models import AnalysisSnapshot, TopicSkill, WeakRecord

STAGES = [("learn", "Learn", [("Watch the best-pick video and read the notes", "resources"), ("Review key terms with flashcards", "cards")]),
          ("practice", "Practice", [("Take a targeted practice test", "practice"), ("Revisit every wrong answer", "practice"), ("10 minutes of flashcards daily", "cards")]),
          ("revise", "Revise", [("Mixed test to confirm mastery", "practice"), ("Spaced flashcards to lock it in", "cards")])]


def _series(df, s, t):
    d = df[(df.subject == s) & (df.topic == t)].sort_values(["date", "id"])
    return d.pct.tolist(), d.date.tolist()


def refresh_progress(db, st):
    """Create/refresh weak-topic records and today's analysis snapshot."""
    df = marks_df(db, st.id); a = analyze(df, st); today = date.today()
    for t in a["topics"]:
        vals, dates = _series(df, t["subject"], t["topic"])
        if not vals:
            continue
        cum = [sum(vals[:i + 1]) / (i + 1) for i in range(len(vals))]
        recent = sum(vals[-2:]) / len(vals[-2:])
        rec = db.query(WeakRecord).filter_by(student_id=st.id, subject_name=t["subject"], topic_name=t["topic"]).first()
        if rec is None:
            i = next((i for i, c in enumerate(cum) if c < WEAK), None)
            if i is not None:
                db.add(WeakRecord(student_id=st.id, subject_name=t["subject"], topic_name=t["topic"], first_weak_on=dates[i], baseline_pct=round(cum[i], 1)))
        elif recent >= WEAK and rec.resolved_on is None:
            rec.resolved_on = today
        elif recent < WEAK and rec.resolved_on is not None:
            rec.resolved_on = None
    rated = [s["avg"] for s in a["subjects"] if s["avg"] is not None]
    if rated:
        snap = db.query(AnalysisSnapshot).filter_by(student_id=st.id, taken_on=today).first() or AnalysisSnapshot(student_id=st.id, taken_on=today)
        snap.overall = round(sum(rated) / len(rated), 1); snap.weak_count = len(a["weak_topics"])
        snap.detail = json.dumps([{"s": t["subject"], "t": t["topic"], "avg": t["avg"], "band": t["band"]} for t in a["topics"] if t["avg"] is not None])
        db.add(snap)
    db.commit()


def roadmap(stage):
    cur = [s[0] for s in STAGES].index(stage)
    return [{"stage": lbl, "state": "done" if i < cur else "current" if i == cur else "todo", "tasks": tasks} for i, (_, lbl, tasks) in enumerate(STAGES)]


def weak_overview(db, st, a=None):
    df = marks_df(db, st.id); a = a or analyze(df, st); target = st.target_pct or 75
    skills = {(s.subject_name, s.topic_name): s for s in db.query(TopicSkill).filter_by(student_id=st.id)}
    items = []
    for rec in db.query(WeakRecord).filter_by(student_id=st.id).all():
        vals, _ = _series(df, rec.subject_name, rec.topic_name)
        base = rec.baseline_pct
        latest = round(sum(vals[-2:]) / len(vals[-2:]), 1) if vals else base
        prog = 100 if latest >= target else max(0, min(100, round(100 * (latest - base) / max(target - base, 1))))
        status = "mastered" if latest >= target else "recovered" if rec.resolved_on else "improving" if latest > base + 5 else "needs work"
        stage = "revise" if status in ("mastered", "recovered") else "learn" if prog < 35 else "practice" if prog < 70 else "revise"
        sk = skills.get((rec.subject_name, rec.topic_name))
        items.append({"subject": rec.subject_name, "topic": rec.topic_name, "baseline": base, "latest": latest, "target": target, "progress": prog,
                      "status": status, "stage": stage, "first_weak_on": str(rec.first_weak_on), "resolved_on": str(rec.resolved_on) if rec.resolved_on else None,
                      "attempts": len(vals), "history": [round(v, 1) for v in vals], "skill": round(sk.skill, 1) if sk else None, "roadmap": roadmap(stage)})
    items.sort(key=lambda i: (i["status"] in ("recovered", "mastered"), i["progress"]))
    return items
