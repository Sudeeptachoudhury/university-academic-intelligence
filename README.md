# University Academic Intelligence Platform

Full-stack academic analytics app: FastAPI + SQLAlchemy (SQLite / PostgreSQL / MySQL) + Pandas + scikit-learn + vanilla JS.

## Run
```
python -m venv venv && venv\Scripts\activate      # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```
Open http://127.0.0.1:8000  (API docs: /docs)

## Use PostgreSQL / MySQL
```
set DATABASE_URL=postgresql+psycopg2://user:pass@localhost/academic
set DATABASE_URL=mysql+pymysql://user:pass@localhost/academic
```
(install `psycopg2-binary` or `pymysql`; tables are created automatically)

## How it works
- **Setup**: university, branch, semester, subjects and topics are stored relationally.
- **Marks**: per subject/topic tests; practice-test results feed back automatically.
- **Analytics (Pandas)**: averages per subject/topic, bands (weak <60, moderate <75, strong).
- **ML (scikit-learn)**: LinearRegression over each subject's score history gives a trend and next-score prediction.
- **Study plan**: weekly hours split by weakness weight, scheduled Mon-Sat, Sunday for revision.
- **Resources**: topic-targeted video/notes/NPTEL links, depth depends on weakness.
- **Practice**: only `verified=True` questions from the question bank are served. Add more rows to the `questions` table.

## Resume bullets
- Built a full-stack academic analytics platform (FastAPI, SQLAlchemy, SQL, JavaScript) with REST APIs, relational schema and a Chart.js dashboard.
- Implemented Pandas analytics and a scikit-learn regression model to detect weak topics and predict next-test performance.
- Designed a feedback loop where verified-question practice tests update performance data and regenerate personalized study plans.

## New in v2
Dashboard (stats, streak, XP levels, target goal, progress chart), radar chart, study-plan checklist with weekly progress,
one-question-at-a-time practice with timer and confetti, mark deletion, CSV export, dark mode, and a Question Bank where
submitted questions stay unverified until verified with `ADMIN_KEY` (env var, default `admin123`; change it).
