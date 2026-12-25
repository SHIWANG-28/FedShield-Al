import { useState } from "react";
import jsPDF from "jspdf";

export default function RiskPredictor() {
  const [form, setForm] = useState({
    age: "",
    systolicBp: "",
    diastolicBp: "",
    sugar: "",
    heartRate: "",
  });
  const [result, setResult] = useState(null);

  const update = (key, value) => setForm({ ...form, [key]: value });

  const checkVitals = () => {
    const age = Number(form.age);
    const systolic = Number(form.systolicBp);
    const diastolic = Number(form.diastolicBp);
    const sugar = Number(form.sugar);
    const heartRate = Number(form.heartRate);
    const flags = [];
    const actions = [];
    let level = "Routine";

    if (systolic >= 180 || diastolic >= 120) {
      level = "Urgent";
      flags.push("Blood pressure is in a very high range.");
      actions.push("Seek urgent medical advice, especially with chest pain, weakness, severe headache, confusion, or shortness of breath.");
    } else if (systolic >= 140 || diastolic >= 90) {
      level = "Needs follow-up";
      flags.push("Blood pressure is in a high range.");
      actions.push("Repeat the measurement correctly and discuss repeated high readings with a clinician.");
    }

    if (sugar >= 200) {
      level = level === "Urgent" ? "Urgent" : "Needs follow-up";
      flags.push("Blood sugar is high for many contexts.");
      actions.push("Ask a clinician about glucose/A1C testing and diabetes evaluation.");
    }

    if (heartRate > 120 || heartRate < 50) {
      level = level === "Routine" ? "Needs follow-up" : level;
      flags.push("Heart rate is outside a typical resting range.");
      actions.push("Recheck at rest and seek care if there are symptoms like dizziness, fainting, chest pain, or breathlessness.");
    }

    if (age >= 60) {
      flags.push("Age can increase risk for heart disease and stroke.");
    }

    if (flags.length === 0) {
      flags.push("No urgent threshold flags were found in these basic vitals.");
      actions.push("Keep routine checkups and track readings over time.");
    }

    setResult({
      level,
      flags,
      actions,
      note: "This is a basic vitals safety check, not a diagnosis.",
    });
  };

  const downloadReport = () => {
    const doc = new jsPDF();
    doc.text("FedShield AI Vitals Safety Report", 20, 20);
    doc.text(`Age: ${form.age}`, 20, 40);
    doc.text(`Systolic BP: ${form.systolicBp}`, 20, 50);
    doc.text(`Diastolic BP: ${form.diastolicBp}`, 20, 60);
    doc.text(`Blood Sugar: ${form.sugar}`, 20, 70);
    doc.text(`Heart Rate: ${form.heartRate}`, 20, 80);
    doc.text(`Level: ${result?.level || "Not checked"}`, 20, 100);
    doc.text("This report is educational and is not a medical diagnosis.", 20, 120);
    doc.save("Vitals_Safety_Report.pdf");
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
      <h2>Basic Vitals Safety Check</h2>
      <p style={{ color: "#cbd5e1", marginTop: "8px" }}>
        Quick safety flags for common vitals. Use the real-data model below for heart disease screening.
      </p>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 170px), 1fr))",
          gap: "10px",
          marginTop: "20px",
        }}
      >
        <input placeholder="Age" value={form.age} onChange={(event) => update("age", event.target.value)} />
        <input placeholder="Systolic BP" value={form.systolicBp} onChange={(event) => update("systolicBp", event.target.value)} />
        <input placeholder="Diastolic BP" value={form.diastolicBp} onChange={(event) => update("diastolicBp", event.target.value)} />
        <input placeholder="Blood Sugar" value={form.sugar} onChange={(event) => update("sugar", event.target.value)} />
        <input placeholder="Heart Rate" value={form.heartRate} onChange={(event) => update("heartRate", event.target.value)} />
      </div>

      <div style={{ display: "flex", gap: "10px", flexWrap: "wrap", marginTop: "14px" }}>
        <button
          onClick={checkVitals}
          style={{
            background: "#2563eb",
            color: "white",
            border: "none",
            padding: "10px 16px",
            borderRadius: "8px",
            fontWeight: 700,
          }}
        >
          Check Vitals
        </button>

        <button
          onClick={downloadReport}
          disabled={!result}
          style={{
            background: "#16a34a",
            color: "white",
            border: "none",
            padding: "10px 16px",
            borderRadius: "8px",
            fontWeight: 700,
          }}
        >
          Download Report
        </button>
      </div>

      {result && (
        <div style={{ marginTop: "20px" }}>
          <h3>{result.level}</h3>
          <h4 style={{ marginTop: "12px" }}>Flags</h4>
          <ul style={{ paddingLeft: "20px", color: "#cbd5e1" }}>
            {result.flags.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <h4 style={{ marginTop: "12px" }}>Next steps</h4>
          <ul style={{ paddingLeft: "20px", color: "#cbd5e1" }}>
            {result.actions.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <p style={{ marginTop: "10px", color: "#fcd34d" }}>{result.note}</p>
        </div>
      )}
    </section>
  );
}
