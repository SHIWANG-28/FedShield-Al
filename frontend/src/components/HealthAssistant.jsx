import { useState } from "react";
const API_BASE = "http://127.0.0.1:5000";

export default function HealthAssistant() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [loading, setLoading] = useState(false);

  const askAI = async () => {
    if (!question.trim()) {
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(`${API_BASE}/health/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await response.json();
      setAnswer(data);
    } catch {
      setAnswer({ answer: "Health guide is unavailable. Start the backend and try again.", sources: [], disclaimer: "This information is educational and is not a medical diagnosis." });
    } finally {
      setLoading(false);
    }
  };

  return (
    <section
      style={{
        background: "#111827",
        padding: "25px",
        borderRadius: "12px",
        marginTop: "30px",
        border: "1px solid rgba(148, 163, 184, 0.25)",
      }}
    >
      <h2>Source-Backed Health Assistant</h2>

      <div style={{ display: "flex", gap: "10px", flexWrap: "wrap", marginTop: "16px" }}>
        <input
          style={{
            flex: "1 1 240px",
            minWidth: 0,
            minHeight: "42px",
            padding: "10px",
            borderRadius: "8px",
          }}
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask about symptoms, risk factors, prevention, or urgent signs..."
        />

        <button
          onClick={askAI}
          disabled={loading}
          style={{
            padding: "10px 16px",
            borderRadius: "8px",
            border: "none",
            background: "#2563eb",
            color: "white",
            fontWeight: 700,
          }}
        >
          {loading ? "Searching..." : "Ask"}
        </button>
      </div>

      {answer && (
        <div
          style={{
            marginTop: "20px",
            background: "#0f172a",
            padding: "16px",
            borderRadius: "10px",
            border: "1px solid rgba(148, 163, 184, 0.25)",
          }}
        >
          {answer.topic && <h3>{answer.topic}</h3>}
          <p style={{ marginTop: "8px", color: "#dbeafe", lineHeight: 1.6 }}>
            {answer.answer}
          </p>

          {answer.common_symptoms && (
            <>
              <h4 style={{ marginTop: "14px" }}>Common symptoms</h4>
              <ul style={{ marginTop: "8px", paddingLeft: "20px", color: "#cbd5e1" }}>
                {answer.common_symptoms.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </>
          )}

          {answer.prevention_and_care && (
            <>
              <h4 style={{ marginTop: "14px" }}>Care and prevention</h4>
              <ul style={{ marginTop: "8px", paddingLeft: "20px", color: "#cbd5e1" }}>
                {answer.prevention_and_care.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </>
          )}

          {answer.urgent_signs && (
            <>
              <h4 style={{ marginTop: "14px", color: "#fca5a5" }}>Urgent signs</h4>
              <ul style={{ marginTop: "8px", paddingLeft: "20px", color: "#fecaca" }}>
                {answer.urgent_signs.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </>
          )}

          {answer.sources?.length > 0 && (
            <p style={{ marginTop: "14px", color: "#94a3b8", fontSize: "14px" }}>
              Sources:{" "}
              {answer.sources.map((source, index) => (
                <span key={source.url}>
                  <a href={source.url} target="_blank" rel="noreferrer" style={{ color: "#93c5fd" }}>
                    {source.name}
                  </a>
                  {index < answer.sources.length - 1 ? ", " : ""}
                </span>
              ))}
            </p>
          )}

          <p style={{ marginTop: "10px", color: "#fcd34d", fontSize: "14px" }}>
            {answer.disclaimer}
          </p>
        </div>
      )}
    </section>
  );
}
