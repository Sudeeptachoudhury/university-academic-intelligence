import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import ErrorState from "../components/ErrorState";
import LoadingState from "../components/LoadingState";
import type { Analysis, Student } from "../types";

interface Props {
  student: Student;
  refreshKey: number;
}

export default function SubjectsTopics({ student, refreshKey }: Props) {
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [subjectId, setSubjectId] = useState<number | "all">("all");
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      setAnalysis(await api.analysis(student.id));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not load analysis");
    }
  }, [student.id]);

  useEffect(() => {
    void load();
  }, [load, refreshKey]);

  const topics = useMemo(
    () =>
      (analysis?.topics ?? []).filter(
        (t) => subjectId === "all" || t.subject_id === subjectId,
      ),
    [analysis, subjectId],
  );

  if (error) return <ErrorState message={error} onRetry={() => void load()} />;
  if (!analysis) return <LoadingState label="Loading subjects…" />;

  return (
    <section className="card">
      <div className="row between">
        <h2>Subjects &amp; topics</h2>
        <label>
          Subject{" "}
          <select
            value={subjectId}
            onChange={(e) =>
              setSubjectId(e.target.value === "all" ? "all" : Number(e.target.value))
            }
          >
            <option value="all">All subjects</option>
            {student.subjects.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Subject</th>
              <th>Average</th>
              <th>Tests</th>
              <th>Trend / test</th>
              <th>Predicted next</th>
              <th>Band</th>
            </tr>
          </thead>
          <tbody>
            {analysis.subjects
              .filter((s) => subjectId === "all" || s.id === subjectId)
              .map((s) => (
                <tr key={s.id} className={s.band === "weak" ? "row-weak" : undefined}>
                  <td>{s.name}</td>
                  <td>{s.avg === null ? "—" : `${s.avg}%`}</td>
                  <td>{s.tests}</td>
                  <td>{s.slope > 0 ? `+${s.slope}` : s.slope}</td>
                  <td>{s.predicted === null ? "—" : `${s.predicted}%`}</td>
                  <td><span className={`badge ${s.band}`}>{s.band}</span></td>
                </tr>
              ))}
          </tbody>
        </table>
      </div>

      <h3>Topic-wise scores</h3>
      {topics.length ? (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Topic</th>
                <th>Subject</th>
                <th>Average</th>
                <th>Attempts</th>
                <th>Band</th>
              </tr>
            </thead>
            <tbody>
              {topics.map((t) => (
                <tr key={t.id} className={t.band === "weak" ? "row-weak" : undefined}>
                  <td>{t.topic}</td>
                  <td>{t.subject}</td>
                  <td>{t.avg === null ? "Not tested" : `${t.avg}%`}</td>
                  <td>{t.attempts}</td>
                  <td><span className={`badge ${t.band}`}>{t.band}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p className="muted">No topics for this selection.</p>
      )}
    </section>
  );
}
