import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import ErrorState from "../components/ErrorState";
import LoadingState from "../components/LoadingState";
import { SubjectChart, TimelineChart } from "../components/ScoreChart";
import StatCard from "../components/StatCard";
import type { Analysis, Dashboard as DashboardData, Mark, Student, Summary } from "../types";

interface Props {
  student: Student;
  refreshKey: number;
}

export default function Dashboard({ student, refreshKey }: Props) {
  const [dash, setDash] = useState<DashboardData | null>(null);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [marks, setMarks] = useState<Mark[]>([]);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      const [d, s, a, m] = await Promise.all([
        api.dashboard(student.id),
        api.summary(student.id),
        api.analysis(student.id),
        api.marks(student.id),
      ]);
      setDash(d);
      setSummary(s);
      setAnalysis(a);
      setMarks(m);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load dashboard");
    }
  }, [student.id]);

  useEffect(() => {
    void load();
  }, [load, refreshKey]);

  if (error) return <ErrorState message={error} onRetry={() => void load()} />;
  if (!dash || !summary || !analysis) return <LoadingState label="Loading dashboard…" />;

  const predicted = dash.subjects.filter((s) => s.predicted !== null);
  const avgPredicted = predicted.length
    ? Math.round((predicted.reduce((sum, s) => sum + (s.predicted ?? 0), 0) / predicted.length) * 10) / 10
    : null;
  const latest = marks[0];

  return (
    <section>
      <div className="grid stats">
        <StatCard
          label="Overall average"
          value={dash.overall === null ? "—" : `${dash.overall}%`}
          hint={`Target ${dash.target}%${dash.gap !== null ? ` · gap ${dash.gap}%` : ""}`}
        />
        <StatCard
          label="Latest result"
          value={latest ? `${latest.pct}%` : "—"}
          hint={latest ? `${latest.subject}${latest.topic ? ` · ${latest.topic}` : ""} · ${latest.date}` : "No tests yet"}
        />
        <StatCard
          label="Predicted next score"
          value={avgPredicted === null ? "—" : `${avgPredicted}%`}
          hint="Mean of per-subject regression predictions"
        />
        <StatCard label="Weak topics" value={String(dash.weak_count)} hint={`${dash.tests} tests logged`} />
      </div>

      <div className="card">
        <h2>Next step</h2>
        <p>{dash.next.text}</p>
      </div>

      <div className="card">
        <h2>Subject performance</h2>
        <SubjectChart subjects={dash.subjects} />
      </div>

      {summary.timeline.length >= 2 ? (
        <div className="card">
          <h2>Score trend</h2>
          <TimelineChart timeline={summary.timeline} />
        </div>
      ) : null}

      <div className="card">
        <h2>Weak areas</h2>
        {analysis.weak_topics.length ? (
          <ul className="chips">
            {analysis.weak_topics.map((t) => (
              <li key={t} className="chip weak">{t}</li>
            ))}
          </ul>
        ) : (
          <p className="muted">No weak topics right now. Add more results to keep the analysis honest.</p>
        )}
      </div>
    </section>
  );
}
