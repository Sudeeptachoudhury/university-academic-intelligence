import { useMemo, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../api/client";
import type { Student } from "../types";

interface Props {
  student: Student;
  onAdded: () => void;
}

export default function AddResult({ student, onAdded }: Props) {
  const [subjectId, setSubjectId] = useState(student.subjects[0]?.id ?? 0);
  const [topicId, setTopicId] = useState<number | "">("");
  const [testName, setTestName] = useState("");
  const [score, setScore] = useState("");
  const [maxScore, setMaxScore] = useState("100");
  const [takenOn, setTakenOn] = useState(() => new Date().toISOString().slice(0, 10));
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const subject = useMemo(
    () => student.subjects.find((s) => s.id === subjectId),
    [student.subjects, subjectId],
  );

  async function submit(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    setError(null);
    const scoreNum = Number(score);
    const maxNum = Number(maxScore);
    if (!subjectId) return setError("Choose a subject.");
    if (!testName.trim()) return setError("Enter a test name.");
    if (Number.isNaN(scoreNum) || Number.isNaN(maxNum) || maxNum <= 0 || scoreNum < 0)
      return setError("Enter valid marks.");
    if (scoreNum > maxNum) return setError("Marks obtained cannot exceed total marks.");
    setBusy(true);
    try {
      await api.addMark({
        student_id: student.id,
        subject_id: subjectId,
        topic_id: topicId === "" ? null : topicId,
        test_name: testName.trim(),
        score: scoreNum,
        max_score: maxNum,
        taken_on: takenOn || null,
      });
      setMessage("Result saved. Dashboard, weak areas and study plan have been refreshed.");
      setTestName("");
      setScore("");
      onAdded();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save result");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card narrow">
      <h2>Add test result</h2>
      <form onSubmit={submit} className="form">
        <label>
          Subject
          <select
            value={subjectId}
            onChange={(e) => {
              setSubjectId(Number(e.target.value));
              setTopicId("");
            }}
            required
          >
            {student.subjects.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Topic (optional)
          <select
            value={topicId}
            onChange={(e) => setTopicId(e.target.value === "" ? "" : Number(e.target.value))}
          >
            <option value="">Whole subject</option>
            {(subject?.topics ?? []).map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Test name
          <input value={testName} onChange={(e) => setTestName(e.target.value)} required placeholder="Unit Test 2" />
        </label>
        <div className="row">
          <label>
            Marks obtained
            <input type="number" min={0} step="any" value={score} onChange={(e) => setScore(e.target.value)} required />
          </label>
          <label>
            Total marks
            <input type="number" min={1} step="any" value={maxScore} onChange={(e) => setMaxScore(e.target.value)} required />
          </label>
          <label>
            Date
            <input type="date" value={takenOn} max={new Date().toISOString().slice(0, 10)} onChange={(e) => setTakenOn(e.target.value)} />
          </label>
        </div>
        {error ? <p className="error-text" role="alert">{error}</p> : null}
        {message ? <p className="success-text" role="status">{message}</p> : null}
        <button type="submit" disabled={busy}>
          {busy ? "Saving…" : "Save result"}
        </button>
      </form>
    </section>
  );
}
