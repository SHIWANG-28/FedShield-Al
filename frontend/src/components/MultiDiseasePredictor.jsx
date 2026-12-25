import { useEffect, useState } from "react";

const API_BASE = "http://127.0.0.1:5000";

const fields = [
  { key: "age", label: "Age", type: "number", placeholder: "55" },
  {
    key: "sex",
    label: "Sex",
    type: "select",
    options: [
      { value: "0", label: "Female" },
      { value: "1", label: "Male" },
    ],
  },
  {
    key: "cp",
    label: "Chest Pain Type",
    type: "select",
    options: [
      { value: "1", label: "Typical angina" },
      { value: "2", label: "Atypical angina" },
      { value: "3", label: "Non-anginal pain" },
      { value: "4", label: "Asymptomatic" },
    ],
  },
  { key: "trestbps", label: "Resting BP", type: "number", placeholder: "130" },
  { key: "chol", label: "Cholesterol", type: "number", placeholder: "220" },
  {
    key: "fbs",
    label: "Fasting Sugar >120",
    type: "select",
    options: [
      { value: "0", label: "No" },
      { value: "1", label: "Yes" },
    ],
  },
  {
    key: "restecg",
    label: "Resting ECG",
    type: "select",
    options: [
      { value: "0", label: "Normal" },
      { value: "1", label: "ST-T abnormality" },
      { value: "2", label: "LV hypertrophy" },
    ],
  },
  { key: "thalach", label: "Max Heart Rate", type: "number", placeholder: "150" },
  {
    key: "exang",
    label: "Exercise Angina",
    type: "select",
    options: [
      { value: "0", label: "No" },
      { value: "1", label: "Yes" },
    ],
  },
  { key: "oldpeak", label: "ST Depression", type: "number", step: "0.1", placeholder: "1.0" },
  {
    key: "slope",
    label: "ST Slope",
    type: "select",
    options: [
      { value: "1", label: "Upsloping" },
      { value: "2", label: "Flat" },
      { value: "3", label: "Downsloping" },
    ],
  },
  { key: "ca", label: "Major Vessels", type: "number", placeholder: "0" },
  {
    key: "thal",
    label: "Thal",
    type: "select",
    options: [
      { value: "3", label: "Normal" },
      { value: "6", label: "Fixed defect" },
      { value: "7", label: "Reversible defect" },
    ],
  },
];

const defaultForm = {
  age: "",
  sex: "",
  cp: "",
  trestbps: "",
  chol: "",
  fbs: "",
  restecg: "",
  thalach: "",
  exang: "",
  oldpeak: "",
  slope: "",
  ca: "",
  thal: "",
};

const panelStyle = {
  background: "#111827",
  padding: "25px",
  borderRadius: "12px",
  marginTop: "30px",
  border: "1px solid rgba(148, 163, 184, 0.25)",
};

const inputStyle = {
  width: "100%",
  minHeight: "42px",
  borderRadius: "8px",
  border: "1px solid #334155",
  background: "#0f172a",
  color: "white",
  padding: "10px",
};

function toPayload(form) {
  return Object.fromEntries(
    Object.entries(form).map(([key, value]) => [
      key,
      value === "" ? null : Number(value),
    ])
  );
}

export default function MultiDiseasePredictor() {
  const [form, setForm] = useState(defaultForm);
  const [result, setResult] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API_BASE}/health/diseases`)
      .then((response) => response.json())
      .then((data) => setDiseases(data.diseases || []))
      .catch(() => setDiseases([]));
  }, []);

  const predict = async () => {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API_BASE}/predict/heart-disease`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(toPayload(form)),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Prediction failed");
      }

      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section style={panelStyle}>
      <div style={{ display: "flex", justifyContent: "space-between", gap: "16px", flexWrap: "wrap" }}>
        <div>
          <h2 style={{ marginBottom: "8px" }}>Heart Disease Research Model</h2>
          <p style={{ color: "#cbd5e1", maxWidth: "820px", lineHeight: 1.6 }}>
            This model trains on the public UCI Heart Disease dataset and returns an educational
            uncalibrated model score. It is not a diagnosis or a clinical risk estimate. All fields are required.
          </p>
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 190px), 1fr))",
          gap: "12px",
          marginTop: "20px",
        }}
      >
        {fields.map((field) => (
          <label key={field.key} style={{ display: "grid", gap: "6px", color: "#e5e7eb" }}>
            <span style={{ fontSize: "13px", color: "#cbd5e1" }}>{field.label}</span>
            {field.type === "select" ? (
              <select
                value={form[field.key]}
                onChange={(event) =>
                  setForm({ ...form, [field.key]: event.target.value })
                }
                style={inputStyle}
              >
                <option value="">Select an option</option>
                {field.options.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            ) : (
              <input
                type={field.type}
                step={field.step}
                placeholder={field.placeholder}
                value={form[field.key]}
                onChange={(event) =>
                  setForm({ ...form, [field.key]: event.target.value })
                }
                style={inputStyle}
              />
            )}
          </label>
        ))}
      </div>

      <button
        onClick={predict}
        disabled={loading}
        style={{
          marginTop: "16px",
          padding: "11px 18px",
          border: "none",
          borderRadius: "8px",
          background: "#2563eb",
          color: "white",
          fontWeight: 700,
        }}
      >
        {loading ? "Checking..." : "Calculate Model Score"}
      </button>

      {error && (
        <p style={{ marginTop: "14px", color: "#fca5a5" }}>{error}</p>
      )}

      {result && (
        <div
          style={{
            marginTop: "20px",
            background: "#0f172a",
            border: "1px solid rgba(148, 163, 184, 0.25)",
            borderRadius: "10px",
            padding: "18px",
          }}
        >
          <h3>
            Research model score: {result.model_score}%
          </h3>
          <p style={{ color: "#dbeafe", marginTop: "10px" }}>{result.recommendation}</p>

          <h4 style={{ marginTop: "16px" }}>Threshold-based observations (not model explanations)</h4>
          <ul style={{ marginTop: "8px", paddingLeft: "20px", color: "#cbd5e1" }}>
            {result.explanations.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>

          <p style={{ marginTop: "14px", color: "#94a3b8", fontSize: "14px" }}>
            Model: {result.model.name} | Dataset:{" "}
            <a href={result.model.dataset_url} target="_blank" rel="noreferrer" style={{ color: "#93c5fd" }}>
              {result.model.dataset}
            </a>{" "}
            | Accuracy: {result.model.accuracy}% | ROC AUC: {result.model.roc_auc}%
          </p>
          <p style={{ marginTop: "8px", color: "#fcd34d", fontSize: "14px" }}>
            {result.disclaimer}
          </p>
        </div>
      )}

      <div style={{ marginTop: "24px" }}>
        <h3>Source-Backed Disease Guide</h3>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 230px), 1fr))",
            gap: "12px",
            marginTop: "12px",
          }}
        >
          {diseases.map((disease) => (
            <article
              key={disease.slug}
              style={{
                background: "#0f172a",
                border: "1px solid rgba(148, 163, 184, 0.22)",
                borderRadius: "10px",
                padding: "14px",
              }}
            >
              <h4>{disease.title}</h4>
              <p style={{ marginTop: "8px", color: "#cbd5e1", lineHeight: 1.5 }}>
                {disease.summary}
              </p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
