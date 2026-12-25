import { useEffect, useState } from "react";

const logs = [
  "Planner agent selected hospital clients",
  "Security agent verified model update metadata",
  "Monitor agent tracked model metrics",
  "Explainability agent prepared patient-facing notes",
];

export default function AgentLog() {
  const [visibleLogs, setVisibleLogs] = useState([]);

  useEffect(() => {
    let index = 0;

    const timer = setInterval(() => {
      if (index < logs.length) {
        setVisibleLogs((prev) => [...prev, logs[index]]);
        index += 1;
      }
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  return (
    <section
      style={{
        background: "#111827",
        padding: "20px",
        borderRadius: "12px",
        marginTop: "30px",
        border: "1px solid rgba(148, 163, 184, 0.25)",
      }}
    >
      <h2>Agent Activity</h2>

      {visibleLogs.map((log) => (
        <p key={log} style={{ marginTop: "10px", color: "#cbd5e1" }}>
          {log}
        </p>
      ))}
    </section>
  );
}
