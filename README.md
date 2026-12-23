# University Academic Intelligence Platform

Full-stack academic analytics: **React + TypeScript (Vite)** frontend, **FastAPI** backend,
SQLAlchemy (SQLite locally, PostgreSQL/Neon in production), Pandas analytics and a
scikit-learn regression model for weak-topic detection and next-score prediction.

**Live demo:** https://university-academic-intelligence.onrender.com/  
Create an account, choose **Load demo profile**, then use **Full app / Take tests →** for practice tests, exam simulator, flashcards, My notes, syllabus import and popular CSE subjects. Free Render instance may take about a minute to wake after inactivity.

## Screenshots

![React dashboard](screenshots/01-react-dashboard.png)

![Subjects and topics](screenshots/02-subjects-topics.png)

![Practice review with notes](screenshots/04-practice-review-notes.png)

![Popular CSE subjects](screenshots/05-popular-cse-subjects.png)

## Highlights

- React + TypeScript dashboard, subjects/topics, study plan and add-result views
- FastAPI REST APIs with JWT auth and owner-scoped student profiles
- Practice tests and timed exam simulator with your answer vs correct answer review
- Private per-question My notes and built-in/AI explanations
- Syllabus import with detected-subject checklist and 18 popular CSE subjects
- Weak-topic detection, personalised study plans and next-score prediction
- PostgreSQL/Neon in production, SQLite locally, Docker + Render deployment
- 40 backend tests passing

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
static/              full vanilla-JS app: practice, exam, flashcards, notes, syllabus import
```

The React MVP has four views: **Dashboard** (overall/latest score, subject chart,
weak areas, predicted next score), **Subjects & Topics** (selector, topic scores,
weak highlighted), **Study Plan** (weekly plan, read-only), and **Add Test Result**
(subject/topic/marks/total/date; dashboard refreshes after saving).
Practice tests, flashcards, exam simulator, My notes, syllabus import, popular CSE
subjects and admin review are in the full app at `/static/index.html`, linked from the
React homepage and top bar as **Full app / Take tests →**.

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


## Resume bullets

- Built and deployed a full-stack academic analytics platform (React, TypeScript, FastAPI, SQLAlchemy, PostgreSQL/Neon, Docker, Render) with JWT auth, REST APIs and a live demo.
- Implemented topic-wise performance tracking, weak-area detection, personalised study plans and scikit-learn next-score prediction.
- Added practice/exam testing with answer review, private per-question notes, syllabus subject import and an 18-subject popular CSE catalog; 40 backend tests passing.

## Feature history

- **v5:** exam simulator, insights, reminders, AI/built-in explanations, syllabus import, hand-picked resources, accessibility improvements.
- **v4:** accounts, ownership checks, Docker, Alembic migrations, question review, readiness model.
- **v3:** weak-topic progress, flashcards with spaced repetition, adaptive practice difficulty.
- **v2:** dashboard analytics, streaks/XP, study-hour logging, profile switcher, CSV export, dark mode.
