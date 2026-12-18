import os
from datetime import date
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey, Boolean, Text
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# SQLite by default (zero setup). Switch DB with an env var, e.g.
#   postgresql+psycopg2://user:pass@localhost/academic
#   mysql+pymysql://user:pass@localhost/academic
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./academic.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    university = Column(String(150), nullable=False)
    branch = Column(String(100), nullable=False)
    semester = Column(Integer, nullable=False)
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
