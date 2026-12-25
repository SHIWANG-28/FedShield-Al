import { useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const sampleData = [
  { week: "W1", cases: 120 },
  { week: "W2", cases: 145 },
  { week: "W3", cases: 168 },
  { week: "W4", cases: 190 },
  { week: "W5", cases: 225 },
  { week: "W6", cases: 270 },
];

export default function DiseaseOutbreak() {
  const [prediction, setPrediction] = useState(null);

  const predictOutbreak = () => {
    const latestCases = sampleData[sampleData.length - 1].cases;

    if (latestCases > 250) {
      setPrediction({
        risk: "High outbreak risk",
        probability: "89%",
        recommendation:
          "Increase staff, beds, testing capacity, and public health monitoring.",
      });
    } else if (latestCases > 180) {
      setPrediction({
        risk: "Moderate outbreak risk",
        probability: "65%",
        recommendation:
          "Monitor patient growth and prepare emergency resources.",
      });
    } else {
      setPrediction({
        risk: "Low outbreak risk",
        probability: "25%",
        recommendation: "Continue routine surveillance and monitoring.",
      });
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
      <h2>Disease Outbreak Trend Demo</h2>
      <p style={{ color: "#cbd5e1", marginTop: "8px" }}>
        Aggregated trend simulation from three hospitals. This module is a demo,
        not a public health forecast.
      </p>

      <div style={{ height: "300px", marginTop: "20px" }}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={sampleData}>
            <XAxis dataKey="week" />
            <YAxis />
            <Tooltip />
            <Line
              type="monotone"
              dataKey="cases"
              stroke="#ef4444"
              strokeWidth={3}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <button
        onClick={predictOutbreak}
        style={{
          marginTop: "20px",
          padding: "10px 20px",
          borderRadius: "8px",
          border: "none",
          fontWeight: "bold",
        }}
      >
        Check Trend
      </button>

      {prediction && (
        <div
          style={{
            marginTop: "25px",
            background: "#0f172a",
            padding: "18px",
            borderRadius: "10px",
            border: "1px solid rgba(148, 163, 184, 0.25)",
          }}
        >
          <h3>{prediction.risk}</h3>
          <p style={{ marginTop: "8px" }}>
            <strong>Probability:</strong> {prediction.probability}
          </p>
          <p style={{ marginTop: "8px" }}>
            <strong>Recommendation:</strong> {prediction.recommendation}
          </p>
        </div>
      )}
    </section>
  );
}
