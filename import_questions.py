"""Bulk-load questions: python import_questions.py questions.csv
CSV columns: subject,topic,type,difficulty,text,a,b,c,d,answer,explanation,verified
  mcq   -> answer = A/B/C/D
  blank -> text contains ____ ; answer = accepted answers separated by |
  match -> text = "left=right;left=right;..." ; answer ignored"""
import csv, json, sys
from models import Question, SessionLocal

with open(sys.argv[1], newline="", encoding="utf-8") as f, SessionLocal() as db:
    n = 0
    for r in csv.DictReader(f):
        k = r["type"].strip().lower(); d = min(5, max(1, int(r["difficulty"] or 3)))
        q = Question(subject_name=r["subject"], topic_name=r["topic"], qtype=k, difficulty=d, explanation=r.get("explanation", ""),
                     verified=r.get("verified", "").strip().lower() in ("1", "true", "yes"), source="import", answer="-")
        if k == "mcq":
            q.text, q.option_a, q.option_b, q.option_c, q.option_d, q.answer = r["text"], r["a"], r["b"], r["c"], r["d"], r["answer"].upper()
        elif k == "blank":
            q.text, q.extra = r["text"], json.dumps({"answers": [a.strip() for a in r["answer"].split("|")]})
        else:
            q.text, q.extra = "Match the following", json.dumps({"pairs": [p.split("=", 1) for p in r["text"].split(";")]})
        db.add(q); n += 1
    db.commit(); print(f"Imported {n} questions")
