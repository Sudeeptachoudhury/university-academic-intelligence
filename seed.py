import json
from bank import BANK
from bank_extra import BANK_EXTRA
from models import Question

CATALOG = BANK  # subject -> topic -> questions (used for the sample profile)


def _add(db, subj, topic, q, verified, source):
    kind, d, *r = q
    base = dict(subject_name=subj, topic_name=topic, difficulty=d, qtype=kind, source=source, verified=verified)
    if kind == "mcq":
        t, o, a, e = r
        db.add(Question(text=t, option_a=o[0], option_b=o[1], option_c=o[2], option_d=o[3], answer=a, explanation=e, **base))
    elif kind == "blank":
        t, a, e = r
        db.add(Question(text=t, answer="-", extra=json.dumps({"answers": a}), explanation=e, **base))
    else:
        p, e = r
        db.add(Question(text="Match the following", answer="-", extra=json.dumps({"pairs": p}), explanation=e, **base))


def seed_questions(db):
    db.query(Question).filter(Question.difficulty.is_(None), Question.verified.is_(True)).delete()  # legacy v1 rows
    db.commit()
    if not db.query(Question).filter(Question.source == "seed").count():
        for subj, topics in BANK.items():
            for topic, qs in topics.items():
                for q in qs:
                    _add(db, subj, topic, q, True, "seed")
    if not db.query(Question).filter(Question.source == "draft").count():  # drafts need admin approval
        for subj, topics in BANK_EXTRA.items():
            for topic, qs in topics.items():
                for q in qs:
                    _add(db, subj, topic, q, False, "draft")
    db.commit()
