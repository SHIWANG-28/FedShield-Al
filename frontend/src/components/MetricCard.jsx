export default function MetricCard({ title, value, icon: Icon, detail }) {
  return (
    <article className="metric-card">
      <div className="metric-top"><span>{title}</span><Icon size={18} /></div>
      <strong>{value}</strong>
      <p>{detail}</p>
    </article>
  );
}
