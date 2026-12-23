import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api, clearToken, getToken, setToken } from "./api/client";
import ErrorState from "./components/ErrorState";
import LoadingState from "./components/LoadingState";
import type { Student, StudentSummary } from "./types";
import AddResult from "./views/AddResult";
import Dashboard from "./views/Dashboard";
import StudyPlan from "./views/StudyPlan";
import SubjectsTopics from "./views/SubjectsTopics";

type View = "dashboard" | "subjects" | "plan" | "add";

const VIEWS: { id: View; label: string }[] = [
  { id: "dashboard", label: "Dashboard" },
  { id: "subjects", label: "Subjects & Topics" },
  { id: "plan", label: "Study Plan" },
  { id: "add", label: "Add Test Result" },
];

export default function App() {
  const [email, setEmail] = useState<string | null>(null);
  const [students, setStudents] = useState<StudentSummary[]>([]);
  const [student, setStudent] = useState<Student | null>(null);
  const [view, setView] = useState<View>("dashboard");
  const [refreshKey, setRefreshKey] = useState(0);
  const [booting, setBooting] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadStudents = useCallback(async (preferId?: number) => {
    const list = await api.students();
    setStudents(list);
    const target = list.find((s) => s.id === preferId) ?? list[0];
    setStudent(target ? await api.student(target.id) : null);
  }, []);

  useEffect(() => {
    (async () => {
      if (!getToken()) {
        setBooting(false);
        return;
      }
      try {
        const me = await api.me();
        setEmail(me.email);
        await loadStudents();
      } catch {
        clearToken();
        setEmail(null);
      } finally {
        setBooting(false);
      }
    })();
  }, [loadStudents]);

  async function onAuthed(token: string, userEmail: string) {
    setToken(token);
    setEmail(userEmail);
    setError(null);
    try {
      await loadStudents();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load profiles");
    }
  }

  function logout() {
    clearToken();
    setEmail(null);
    setStudent(null);
    setStudents([]);
  }

  if (booting) return <main className="shell"><LoadingState label="Loading…" /></main>;
  if (!email) return <AuthScreen onAuthed={onAuthed} />;

  return (
    <div className="shell">
      <header className="topbar">
        <div>
          <h1>University Academic Intelligence</h1>
          <p className="muted">
            {student
              ? `${student.name} · ${student.branch} · Semester ${student.semester} · ${student.university}`
              : "Create a profile to begin"}
          </p>
        </div>
        <div className="row">
          {students.length > 1 ? (
            <select
              aria-label="Student profile"
              value={student?.id ?? ""}
              onChange={async (e) => setStudent(await api.student(Number(e.target.value)))}
            >
              {students.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
          ) : null}
          <a className="button-link" href="/static/index.html">Full app / Take tests →</a>
          <span className="muted small">{email}</span>
          <button type="button" className="ghost" onClick={logout}>Log out</button>
        </div>
      </header>

      {error ? <ErrorState message={error} /> : null}

      {!student ? (
        <SetupScreen onCreated={(s) => void loadStudents(s.id)} />
      ) : (
        <>
          <nav className="tabs" aria-label="Views">
            {VIEWS.map((v) => (
              <button
                key={v.id}
                type="button"
                className={view === v.id ? "tab active" : "tab"}
                onClick={() => setView(v.id)}
              >
                {v.label}
              </button>
            ))}
          </nav>
          {view === "dashboard" ? <Dashboard student={student} refreshKey={refreshKey} /> : null}
          {view === "subjects" ? <SubjectsTopics student={student} refreshKey={refreshKey} /> : null}
          {view === "plan" ? <StudyPlan student={student} refreshKey={refreshKey} /> : null}
          {view === "add" ? (
            <AddResult student={student} onAdded={() => setRefreshKey((k) => k + 1)} />
          ) : null}
        </>
      )}
    </div>
  );
}

function AuthScreen({ onAuthed }: { onAuthed: (token: string, email: string) => void }) {
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const res = mode === "login" ? await api.login(email, password) : await api.signup(email, password);
      onAuthed(res.token, res.email);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="shell center">
      <section className="card narrow">
        <h1>University Academic Intelligence</h1>
        <p className="muted">
          Track topic-wise performance, spot weak areas, predict your next score and get a
          personalised weekly study plan.
        </p>
        <form onSubmit={submit} className="form">
          <label>
            Email
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={8}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
            />
          </label>
          {error ? <p className="error-text" role="alert">{error}</p> : null}
          <button type="submit" disabled={busy}>
            {busy ? "Please wait…" : mode === "login" ? "Log in" : "Create account"}
          </button>
        </form>
        <p className="muted">
          {mode === "login" ? "New here? " : "Already have an account? "}
          <button
            type="button"
            className="link"
            onClick={() => setMode(mode === "login" ? "signup" : "login")}
          >
            {mode === "login" ? "Create an account" : "Log in"}
          </button>
        </p>
        <p>
          <a className="button-link" href="/static/index.html">Full app / Take tests →</a>
        </p>
        <p className="muted small">
          Practice tests, exam simulator, flashcards, My notes, syllabus import and popular CSE subjects are in the full app. Use the same email and password there.
        </p>
        <p className="muted small">
          Reviewing the demo? Create an account, then choose “Load demo profile” — sample marks
          are clearly labelled demo data.
        </p>
      </section>
    </main>
  );
}

function SetupScreen({ onCreated }: { onCreated: (s: Student) => void }) {
  const [name, setName] = useState("");
  const [university, setUniversity] = useState("");
  const [branch, setBranch] = useState("CSE");
  const [semester, setSemester] = useState(6);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function create(demo: boolean) {
    setBusy(true);
    setError(null);
    try {
      const catalog = await api.catalog();
      const subjects = Object.entries(catalog).map(([subjectName, topics]) => ({
        name: subjectName,
        topics,
      }));
      const student = await api.createStudent({
        name: demo ? "Demo Student" : name.trim(),
        university: demo ? "Demo University" : university.trim(),
        branch: demo ? "CSE" : branch.trim(),
        semester: demo ? 6 : semester,
        target_pct: 85,
        subjects,
      });
      if (demo) await seedDemoMarks(student);
      onCreated(student);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not create profile");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card narrow">
      <h2>Create your student profile</h2>
      <p className="muted">
        Subjects and topics come from the built-in CSE catalog. Or load a demo profile with
        clearly labelled sample marks to see the dashboard immediately.
      </p>
      <form
        className="form"
        onSubmit={(e) => {
          e.preventDefault();
          void create(false);
        }}
      >
        <label>Name<input value={name} onChange={(e) => setName(e.target.value)} required /></label>
        <label>University<input value={university} onChange={(e) => setUniversity(e.target.value)} required /></label>
        <div className="row">
          <label>Branch<input value={branch} onChange={(e) => setBranch(e.target.value)} required /></label>
          <label>
            Semester
            <input type="number" min={1} max={12} value={semester} onChange={(e) => setSemester(Number(e.target.value))} required />
          </label>
        </div>
        {error ? <p className="error-text" role="alert">{error}</p> : null}
        <button type="submit" disabled={busy}>{busy ? "Creating…" : "Create profile"}</button>
        <button type="button" className="ghost" disabled={busy} onClick={() => void create(true)}>
          Load demo profile (sample data)
        </button>
      </form>
    </section>
  );
}

/** Clearly labelled sample marks so a fresh deployed demo is not blank. */
async function seedDemoMarks(student: Student): Promise<void> {
  const patterns = [42, 55, 48, 63, 71, 66, 78, 82, 58, 74, 88, 91];
  let i = 0;
  for (const subject of student.subjects) {
    for (const topic of subject.topics.slice(0, 2)) {
      for (let attempt = 0; attempt < 2; attempt += 1) {
        const score = patterns[i % patterns.length];
        i += 1;
        const taken = new Date();
        taken.setDate(taken.getDate() - (patterns.length - i) * 3);
        await api.addMark({
          student_id: student.id,
          subject_id: subject.id,
          topic_id: topic.id,
          test_name: `Demo sample test ${attempt + 1}`,
          score,
          max_score: 100,
          taken_on: taken.toISOString().slice(0, 10),
        });
      }
    }
  }
}
