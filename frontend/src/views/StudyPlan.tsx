import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import ErrorState from "../components/ErrorState";
import LoadingState from "../components/LoadingState";
import type { Student, StudyPlan as StudyPlanData } from "../types";

interface Props {
  student: Student;
  refreshKey: number;
}

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export default function StudyPlan({ student, refreshKey }: Props) {
  const [plan, setPlan] = useState<StudyPlanData | null>(null);
  const [hours, setHours] = useState(14);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      setPlan(await api.plan(student.id, hours));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load study plan");
    }
  }, [student.id, hours]);

  useEffect(() => {
    void load();
  }, [load, refreshKey]);

  if (error) return <ErrorState message={error} onRetry={() => void load()} />;
  if (!plan) return <LoadingState label="Building your study plan…" />;

  return (
    <section className="card">
      <div className="row between">
        <h2>Weekly study plan</h2>
        <label>
          Hours / week{" "}
          <input
            type="number"
            min={1}
            max={60}
            value={hours}
            onChange={(e) => setHours(Math.max(1, Number(e.target.value) || 1))}
          />
        </label>
      </div>
      <p className="muted">
        Hours are split by weakness weight from your latest analysis. This view is read-only;
        add a new test result and the plan regenerates.
      </p>
      {plan.note ? <p>{plan.note}</p> : null}
      {plan.sessions.length ? (
        <div className="grid days">
          {DAYS.map((day) => (
            <div key={day} className="day">
              <h3>{day}</h3>
              {(plan.schedule[day] ?? []).length ? (
                <ul>
                  {(plan.schedule[day] ?? []).map((s, i) => (
                    <li key={`${day}-${i}`}>
                      <strong>{s.topic}</strong>
                      <span className="muted"> {s.subject}</span>
                      <br />
                      <span className={`badge ${s.priority}`}>{s.priority}</span>{" "}
                      {s.focus} · {s.hours}h
                      {s.note ? <div className="muted small">{s.note}</div> : null}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="muted small">Rest</p>
              )}
            </div>
          ))}
        </div>
      ) : (
        <p className="muted">No sessions yet — add test results so weak topics can be detected.</p>
      )}
    </section>
  );
}
