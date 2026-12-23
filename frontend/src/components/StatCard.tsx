interface Props {
  label: string;
  value: string;
  hint?: string;
}

export default function StatCard({ label, value, hint }: Props) {
  return (
    <div className="card stat">
      <span className="stat-label">{label}</span>
      <strong className="stat-value">{value}</strong>
      {hint ? <span className="muted">{hint}</span> : null}
    </div>
  );
}
