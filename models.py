import os
<<<<<<< HEAD
from datetime import date, datetime
from sqlalchemy import DateTime, UniqueConstraint, create_engine, inspect, text, Column, Integer, String, Float, Date, ForeignKey, Boolean, Text
=======
from datetime import date
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey, Boolean, Text
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# SQLite by default (zero setup). Switch DB with an env var, e.g.
#   postgresql+psycopg2://user:pass@localhost/academic
#   mysql+pymysql://user:pass@localhost/academic
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./academic.db")
<<<<<<< HEAD
# Hosted Postgres (Neon/Render) hands out postgres:// or postgresql:// URLs;
# SQLAlchemy needs the driver-qualified form.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len("postgres://"):]
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len("postgresql://"):]
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    pool_pre_ping=not DATABASE_URL.startswith("sqlite"),
)
=======
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


<<<<<<< HEAD
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(200), unique=True, nullable=False, index=True)
    password_hash = Column(String(300), nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(Date, default=date.today)


=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    university = Column(String(150), nullable=False)
    branch = Column(String(100), nullable=False)
    semester = Column(Integer, nullable=False)
<<<<<<< HEAD
    target_pct = Column(Float, default=75)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    exam_date = Column(Date, nullable=True)
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
    subjects = relationship("Subject", back_populates="student", cascade="all, delete-orphan")


class Subject(Base):
    __tablename__ = "subjects"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    name = Column(String(150), nullable=False)
    student = relationship("Student", back_populates="subjects")
    topics = relationship("Topic", back_populates="subject", cascade="all, delete-orphan")


class Topic(Base):
    __tablename__ = "topics"
    id = Column(Integer, primary_key=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    name = Column(String(150), nullable=False)
    subject = relationship("Subject", back_populates="topics")


class Mark(Base):
    __tablename__ = "marks"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=True)
    test_name = Column(String(100), nullable=False)
    score = Column(Float, nullable=False)
    max_score = Column(Float, nullable=False)
    taken_on = Column(Date, default=date.today)


class Question(Base):
    """Question bank. Only rows with verified=True are ever served."""
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True)
    subject_name = Column(String(150), index=True)
    topic_name = Column(String(150), index=True)
    text = Column(Text, nullable=False)
    option_a = Column(String(300)); option_b = Column(String(300))
    option_c = Column(String(300)); option_d = Column(String(300))
    answer = Column(String(1), nullable=False)
    explanation = Column(Text)
    verified = Column(Boolean, default=False)
<<<<<<< HEAD
    qtype = Column(String(10), default="mcq")      # mcq | blank | match
    difficulty = Column(Integer, default=3)        # 1 (very easy) .. 5 (expert)
    extra = Column(Text)                           # JSON: blank answers / match pairs
    source = Column(String(10), default="user")


class StudySession(Base):
    __tablename__ = "study_sessions"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_name = Column(String(150), nullable=False)
    topic_name = Column(String(150))
    hours = Column(Float, nullable=False)
    done_on = Column(Date, default=date.today)


class TopicSkill(Base):
    """Per-student, per-topic skill rating (1-5) that drives adaptive difficulty."""
    __tablename__ = "topic_skills"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_name = Column(String(150), nullable=False)
    topic_name = Column(String(150), nullable=False)
    skill = Column(Float, default=3.0)
    tests = Column(Integer, default=0)


class CardProgress(Base):
    """Leitner-box spaced repetition state for flashcards."""
    __tablename__ = "card_progress"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    box = Column(Integer, default=1)
    due_on = Column(Date, default=date.today)


class WeakRecord(Base):
    """Permanent record of a topic ever flagged weak (survives deleted marks)."""
    __tablename__ = "weak_records"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_name = Column(String(150), nullable=False)
    topic_name = Column(String(150), nullable=False)
    first_weak_on = Column(Date, default=date.today)
    baseline_pct = Column(Float, nullable=False)
    resolved_on = Column(Date, nullable=True)


class AnalysisSnapshot(Base):
    """One analysis snapshot per student per day, so users can look back."""
    __tablename__ = "analysis_snapshots"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    taken_on = Column(Date, default=date.today)
    overall = Column(Float)
    weak_count = Column(Integer, default=0)
    detail = Column(Text)


class Attempt(Base):
    """Every answered practice question, with the model's predicted probability of a correct answer at that time."""
    __tablename__ = "attempts"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_name = Column(String(150), nullable=False)
    topic_name = Column(String(150), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    difficulty = Column(Integer, default=3)
    p_pred = Column(Float, nullable=False)
    correct = Column(Float, nullable=False)  # 0..1 (partial credit for match questions)
    taken_on = Column(Date, default=date.today)
    taken_at = Column(DateTime, default=datetime.utcnow)


class ExamSession(Base):
    __tablename__ = "exam_sessions"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    question_ids = Column(Text, nullable=False)  # JSON list
    started_at = Column(DateTime, default=datetime.utcnow)
    minutes = Column(Integer, nullable=False)
    negative = Column(Float, default=0.0)
    submitted = Column(Boolean, default=False)
    score = Column(Float)


class QuestionNote(Base):
    """A user's private note on one question. One note per (user, question); editable.

    Notes belong to the account, not a student profile, and are never shown to
    other users — every query filters by the signed-in user's id.
    """
    __tablename__ = "question_notes"
    __table_args__ = (UniqueConstraint("user_id", "question_id", name="uq_question_notes_user_question"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, index=True)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Pin(Base):
    """Hand-picked resource for a topic (edited by admins, no code change needed)."""
    __tablename__ = "pins"
    id = Column(Integer, primary_key=True)
    subject_name = Column(String(150), nullable=False)
    topic_name = Column(String(150), nullable=False)
    kind = Column(String(10), nullable=False)  # video | notes
    title = Column(String(200), nullable=False)
    url = Column(String(500), nullable=False)


def migrate_schema(engine, Base):
    """Add columns introduced after a database was first created (keeps existing data)."""
    insp = inspect(engine)
    with engine.begin() as c:
        for t in Base.metadata.sorted_tables:
            if not insp.has_table(t.name):
                continue
            have = {col["name"] for col in insp.get_columns(t.name)}
            for col in t.columns:
                if col.name not in have:
                    c.execute(text(f"ALTER TABLE {t.name} ADD COLUMN {col.name} {col.type.compile(engine.dialect)}"))
        if insp.has_table("students"):
            c.execute(text("UPDATE students SET target_pct = 75 WHERE target_pct IS NULL"))
=======
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
