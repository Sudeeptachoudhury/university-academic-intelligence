# University Academic Intelligence Platform

<<<<<<< HEAD
Full-stack academic analytics: **React + TypeScript (Vite)** frontend, **FastAPI** backend,
SQLAlchemy (SQLite locally, PostgreSQL/Neon in production), Pandas analytics and a
scikit-learn regression model for weak-topic detection and next-score prediction.

## Architecture

```
frontend/            React + TypeScript SPA (Vite)
  src/api/client.ts  typed API client (one function per endpoint, JWT bearer token)
  src/types.ts       response types matching the FastAPI payloads
  src/views/         Dashboard, SubjectsTopics, StudyPlan, AddResult
  src/components/    StatCard, ScoreChart (Recharts), Loading/Error states
main.py              FastAPI app; serves frontend/dist at / when built
auth.py              signup/login (scrypt + JWT); every /api route needs a token
analytics.py         Pandas averages/bands + LinearRegression trend & prediction
models.py            SQLAlchemy models; DATABASE_URL env var selects the database
static/              legacy vanilla-JS UI, kept as fallback if frontend/dist is absent
```

The React MVP has four views: **Dashboard** (overall/latest score, subject chart,
weak areas, predicted next score), **Subjects & Topics** (selector, topic scores,
weak highlighted), **Study Plan** (weekly plan, read-only), and **Add Test Result**
(subject/topic/marks/total/date; dashboard refreshes after saving).
Practice tests, flashcards, exam simulator and admin review still exist in the API
and legacy UI; they are intentionally out of scope for this MVP frontend.

## Run locally (development)

Backend (terminal 1):
```
python -m venv venv
venv\Scripts\activate        # Windows;  source venv/bin/activate on macOS/Linux
pip install -r requirements.txt
uvicorn main:app --reload    # http://127.0.0.1:8000  (API docs: /docs, health: /health)
```

Frontend (terminal 2, hot reload, /api proxied to the backend):
```
cd frontend
npm install
npm run dev                  # http://localhost:5173
```

Production-style single origin (FastAPI serves the built frontend):
```
cd frontend && npm install && npm run build && cd ..
uvicorn main:app --host 0.0.0.0 --port 8000
# open http://127.0.0.1:8000
```

First use: **Create an account**, then either create a profile or choose
**Load demo profile** — that seeds clearly labelled sample marks ("Demo sample test")
so the dashboard, weak areas, prediction and study plan are populated immediately.

## Deploy free: Render + Neon

1. Create a free PostgreSQL project at neon.tech and copy the **pooled**
   connection string (keep `?sslmode=require`). Never commit it.
2. Push this repo to GitHub (`.env`, `node_modules`, `frontend/dist`, local DBs are gitignored).
3. On render.com: **New → Web Service → connect the repo**. Render detects the
   `Dockerfile` (multi-stage: builds the React frontend, then the Python API).
   - Health Check Path: `/health`
   - Instance type: Free
4. Environment variables in Render:
   - `DATABASE_URL` = Neon pooled connection string
   - `SECRET_KEY` = long random string (`python -c "import secrets;print(secrets.token_hex(32))"`)
   - `ADMIN_EMAILS` = your email (optional; otherwise first signup is admin)
5. Deploy, then verify in an incognito window: sign up, load the demo profile,
   check Dashboard / Subjects & Topics / Study Plan, add a test result and confirm
   the dashboard updates. Wake the app a minute before any demo — free instances
   sleep after inactivity and cold-start slowly.

`render.yaml` in the repo root captures the same settings as infrastructure-as-code.
Do not use SQLite on Render: its filesystem is ephemeral and data would vanish on redeploy.

## AI explain assistant (optional)

The **🤖 Explain this** button on practice/exam review and Insights works either way:

- **No key set (default):** a clearly labelled **built-in explanation** composed from the
  question bank — your answer vs the correct answer, the stored textbook note and the topic.
  It is offline and free; it is not AI and does not pretend to be.
- **Real AI explanations:** set `ANTHROPIC_API_KEY` in the **server** environment
  (optionally `ANTHROPIC_MODEL` to pick a model). The response is then labelled
  "AI explanation". Limited to 20 explanations per user per hour, approved questions only.

Enable it locally (same terminal that runs `uvicorn`, then restart the server):

```
# macOS / Linux
export ANTHROPIC_API_KEY="sk-ant-..."
# Windows PowerShell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

Enable it on Render: open your Web Service → **Environment** → **Add Environment Variable**
→ key `ANTHROPIC_API_KEY`, value your Anthropic API key → save (Render redeploys).
Optionally add `ANTHROPIC_MODEL` the same way.

Never put the key in browser code, git, screenshots or chat — it lives only in the
server environment. Removing the variable switches back to the built-in explanation.

## My notes (private per-question notes)

On practice/exam review cards and Insights "Questions you keep missing", each question has a
**📝 My note** box: write the idea in your own words, **Save note**, edit it any time, or
**Delete note**. One note per question per account (max 5,000 characters); saving empty text
clears it. Notes are **private** — they are tied to your login, other users can never see or
change them, and they are not sent to the AI provider. Your note is shown back to you inside
the built-in (and AI) explanation, so a question with no textbook note still has your own
revision cue. API: `GET/PUT/DELETE /api/questions/{id}/note` and `GET /api/notes`
(all require login; practice/exam review payloads include `my_note`).

## Adding subjects (syllabus + popular CSE)

On the Profile page there are two ways to add subjects without typing every topic:

- **📄 Add subjects from a syllabus** — paste syllabus text or upload a PDF/TXT, click
  **Suggest topics**, then tick which detected subjects to add (**Add selected subjects**
  or **Add all**). The chosen file can be removed with **✕ Remove file** to fall back to
  pasted text.
- **🎓 Add popular CSE subjects** — 18 popular CSE subjects (DSA, OOP, DBMS, OS, CN,
  ToC, Compiler Design, COA, Discrete Maths, Probability & Statistics, ML, AI, Web
  Development, Software Engineering, Cyber Security, Cloud, Data Science, System
  Design), each with core topics. 🎯 marks subjects with built-in practice questions.

Adding always **merges**: existing subjects gain only new topics, duplicates are skipped,
and nothing already in your profile/list is overwritten. With an existing profile the
subjects are saved straight into it; before creating a profile they merge into the
subjects list, which you then save with **Create profile**. API:
`GET /api/popular-subjects` and `POST /api/student/{id}/subjects`
(owner-only, idempotent; returns the updated student plus added/skipped counts).

## Tests

```
pip install -r requirements-dev.txt
pytest -q
cd frontend && npm run typecheck && npm run build
```

## Known limitations

- Study Plan view is read-only; marking sessions done is not in the MVP frontend.
- Practice/flashcards/exam/admin features are API + legacy-UI only for now.
- Score prediction is a per-subject linear regression on test history — explainable,
  but not a validated forecasting model.
- Demo profile marks are sample data, not real student results.

---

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
- **Resources**: one "best pick" step-by-step plan per weak topic (watch, read, practice) from top creators, NPTEL, freeCodeCamp, GfG; plus ordered learning paths per subject (see resources.py).
- **Practice**: only `verified=True` questions from the question bank are served. Add more rows to the `questions` table.

## Resume bullets
- Built a full-stack academic analytics platform (FastAPI, SQLAlchemy, SQL, JavaScript) with REST APIs, relational schema and a Chart.js dashboard.
- Implemented Pandas analytics and a scikit-learn regression model to detect weak topics and predict next-test performance.
- Designed a feedback loop where verified-question practice tests update performance data and regenerate personalized study plans.

## New in v2
Dashboard (stats, streak, XP levels, target goal, progress chart), radar chart, study-plan checklist with weekly progress,
one-question-at-a-time practice with timer and confetti, mark deletion, CSV export, dark mode, and a Question Bank where
submitted questions stay unverified until verified with `ADMIN_KEY` (env var, default `admin123`; change it).

## New in v2
Dashboard (overall ring, goal gap, exam countdown), streaks, XP/levels and badges, study-hour logging from the plan, profile switcher, CSV export, mark deletion, dark/light theme, radar + trend charts and topic heatmap.
If upgrading from v1, delete the old `academic.db` (schema changed).

## New in v3
- **Weak Topics page**: permanent history of every topic you've been weak in, a progress bar (baseline to recent form to your goal), a Learn/Practice/Revise roadmap, and a look-back timeline. The weekly study plan reads this progress and shifts hours accordingly.
- **Flashcards**: spaced repetition (Leitner boxes), ~70% from weak topics and ~30% from strong ones.
- **Question bank**: MCQ, fill in the blank, match the following, rated 1 to 5. Add more with `python import_questions.py file.csv` (format in the script header) or `POST /api/questions`.
- **Adaptive practice**: a topic's first test uses a general difficulty mix; afterwards difficulty follows your per-topic skill rating (Elo-style), updated after every question.
- Existing databases are upgraded automatically (new columns are added, data is kept).


## v4: accounts, tests, Docker, migrations
**Run locally**
```
pip install -r requirements.txt
set SECRET_KEY=<long random string>      # python -c "import secrets;print(secrets.token_hex(32))"
set ADMIN_EMAILS=you@example.com          # who can approve questions (if unset, the first account to sign up is admin)
uvicorn main:app --reload
```
Sign up on the first screen. Every API call needs the login token, and each user only ever sees their own profiles. Profiles created before logins existed are adopted by the first account that signs up.

**Tests**: `pip install -r requirements-dev.txt && pytest -q` (grading, adaptive difficulty, weak-topic progress, flashcards, login and ownership checks). GitHub Actions runs them on every push.

**Migrations (Alembic)**: the app applies migrations at start-up. After changing `models.py`: `alembic revision --autogenerate -m "describe change"`, review the generated file, commit it.

**Docker + PostgreSQL**: copy `.env.example` to `.env`, fill it in, then `docker compose up --build` and open http://localhost:8000.

**Deploy (Render or Railway)**: create a PostgreSQL database, deploy this repo with the Dockerfile, and set `DATABASE_URL` (use the `postgresql+psycopg2://` form), `SECRET_KEY`, `ADMIN_EMAILS`.

**Question review**: new questions (`POST /api/questions` or `python import_questions.py file.csv`) start unapproved. Admins approve or reject them on the Review tab; only approved questions reach tests and flashcards.

**Readiness model**: P(correct) = sigmoid(topic skill - question difficulty), a one-parameter logistic (Rasch/IRT) model trained online after every answer. The Analysis page reports its accuracy and Brier score on predictions made before each answer.


## v5: exam simulator, insights, reminders, AI helper, syllabus import
- **Exam simulator**: timed, negative marking (set per exam), auto-submit at zero, topic-wise report; results feed marks and the weak-topic tracker. The server records time used and flags late submissions.
- **Insights**: accuracy by question type, difficulty, weekday and time of day (only from groups of 5+ answers), and questions you keep missing.
- **Reminders**: a dashboard card plus optional browser notifications while the tab is open. Email reminders would need an SMTP server and a scheduler (not included).
- **AI explain button**: works without a key via a labelled built-in explanation from the question bank; set `ANTHROPIC_API_KEY` (and optionally `ANTHROPIC_MODEL`) on the server for real AI explanations. The key never reaches the browser; limited to 20 explanations per user per hour and only for approved questions.
- **Syllabus import** (Profile page): paste text or upload a TXT/PDF. A heuristic parser suggests subjects and topics for you to check. Scanned (image-only) PDFs are not supported.
- **Hand-picked resources**: admins pin a video or notes link per topic (Review tab); pins replace the automatic suggestion. https links only.
- **Assistant-drafted questions**: 60 extra DBMS questions (20 per topic) load as unapproved drafts. Read them, then approve on the Review tab ("Approve all assistant drafts" is there for convenience, skim first).
- **Accessibility**: status shown with symbols as well as colour, field labels, focus outlines, reduced-motion support, flashcard keyboard shortcuts (Space flips, 1 or Left = again, 2 or Right = got it).
- Database change shipped as Alembic migration `0002`.
=======
A full-stack academic analytics web app. Enter your university, branch, semester and subjects, record test marks, and the platform finds your weak topics, predicts your next score, builds a weekly study plan, recommends resources and gives you practice tests.

**Tech stack:** Python, FastAPI, SQLAlchemy, SQLite (PostgreSQL/MySQL supported), Pandas, scikit-learn, HTML/CSS, JavaScript, Chart.js

## Screenshots

![Dashboard](screenshots/dashboard.png)
![Analysis](screenshots/analysis.png)
![Marks](screenshots/marks.png)
![Study Plan](screenshots/studyplan.png)
![Resources](screenshots/resources.png)

## Features

- **Profile setup:** university, branch, semester, subjects and topics stored in a relational database.
- **Marks tracking:** record tests per subject or topic, delete entries, export all marks as CSV.
- **Weak-area detection:** Pandas computes averages per subject and topic and labels each weak (below 60%), moderate (below 75%) or strong.
- **Score prediction:** a scikit-learn `LinearRegression` model over each subject's score history gives a trend and a predicted next score.
- **Personalized study plan:** weekly hours are split by weakness, scheduled Monday to Saturday with Sunday for revision, with a checklist and progress bar.
- **Resource recommendations:** topic-specific video, notes and NPTEL links, with beginner material for weak topics.
- **Practice tests:** one question at a time with a timer. Only verified questions are served, and results feed back into your analysis.
- **Question bank:** contributed questions stay unverified until approved with an admin key.
- **Dashboard:** overall average, streak, XP levels, target goal, progress chart, radar chart and dark mode.

## Project structure

```
├── main.py          # FastAPI routes
├── models.py        # SQLAlchemy models and database setup
├── analytics.py     # Pandas analytics, ML trend model, study plan
├── seed.py          # Starter question bank
├── requirements.txt
├── static/          # Frontend (HTML, CSS, JavaScript)
└── screenshots/     # README images
```

## Run locally

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Interactive API docs are at http://127.0.0.1:8000/docs.

On macOS/Linux, activate with `source venv/bin/activate`.

## Use PostgreSQL or MySQL

SQLite is used by default. To switch, install the driver (`psycopg2-binary` or `pymysql`) and set `DATABASE_URL` before starting the server. Tables are created automatically.

PowerShell:
```
$env:DATABASE_URL="postgresql+psycopg2://user:pass@localhost/academic"
```

Command Prompt:
```
set DATABASE_URL=mysql+pymysql://user:pass@localhost/academic
```

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | Database connection string | `sqlite:///./academic.db` |
| `ADMIN_KEY` | Key required to verify questions | `admin123` (change this before deploying) |

## API overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/student` | Create a profile with subjects and topics |
| POST | `/api/marks` | Add a test result |
| GET | `/api/student/{id}/analysis` | Weak subjects and topics, predictions |
| GET | `/api/student/{id}/plan` | Weekly study plan |
| GET | `/api/student/{id}/resources` | Recommended learning resources |
| GET / POST | `/api/practice/...` | Fetch and submit practice tests |

See `/docs` for the full list.

## Future improvements

- User login and authentication
- Importing marks from CSV
- A larger verified question bank
- Cloud deployment
>>>>>>> 851f9822e7d66525a2bb733c826750e2d6bb98b1
