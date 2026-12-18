# University Academic Intelligence Platform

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