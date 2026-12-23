import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { SubjectAnalysis, Summary } from "../types";

const BAND_COLORS: Record<string, string> = {
  weak: "#dc2626",
  moderate: "#d97706",
  strong: "#16a34a",
  untested: "#9ca3af",
};

export function SubjectChart({ subjects }: { subjects: SubjectAnalysis[] }) {
  const data = subjects
    .filter((s) => s.avg !== null)
    .map((s) => ({ name: s.name, avg: s.avg, predicted: s.predicted, band: s.band }));
  if (!data.length) return <p className="state">No marks yet — add a test result to see subject performance.</p>;
  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data} margin={{ top: 8, right: 16, bottom: 40, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" angle={-18} textAnchor="end" interval={0} height={60} tick={{ fontSize: 11 }} />
        <YAxis domain={[0, 100]} unit="%" />
        <Tooltip formatter={(v: number, name: string) => [`${v}%`, name]} />
        <Bar dataKey="avg" name="Average">
          {data.map((d) => (
            <Cell key={d.name} fill={BAND_COLORS[d.band]} />
          ))}
        </Bar>
        <Bar dataKey="predicted" name="Predicted next" fill="#2563eb" opacity={0.55} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function TimelineChart({ timeline }: { timeline: Summary["timeline"] }) {
  if (timeline.length < 2) return null;
  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={timeline} margin={{ top: 8, right: 16, bottom: 8, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" tick={{ fontSize: 11 }} />
        <YAxis domain={[0, 100]} unit="%" />
        <Tooltip formatter={(v: number) => [`${v}%`, "Daily average"]} />
        <Line type="monotone" dataKey="avg" stroke="#2563eb" strokeWidth={2} dot={{ r: 3 }} />
      </LineChart>
    </ResponsiveContainer>
  );
}
