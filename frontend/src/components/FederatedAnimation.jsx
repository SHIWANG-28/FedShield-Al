import { useEffect, useState } from "react";

const hospitals = ["Hospital 1", "Hospital 2", "Hospital 3"];

export default function FederatedAnimation() {
  const [step, setStep] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setStep((prev) => (prev < 3 ? prev + 1 : 0));
    }, 1500);

    return () => clearInterval(timer);
  }, []);

  return (
    <section
      style={{
        background: "#111827",
        padding: "25px",
        borderRadius: "12px",
        marginTop: "30px",
        textAlign: "center",
        border: "1px solid rgba(148, 163, 184, 0.25)",
      }}
    >
      <h2>Federated Learning Network</h2>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 160px), 1fr))",
          gap: "16px",
          marginTop: "30px",
        }}
      >
        {hospitals.map((hospital, index) => (
          <div key={hospital}>
            <h3>{hospital}</h3>
            <p>{step === index ? "Sending update" : "Trained locally"}</p>
          </div>
        ))}
      </div>

      <h3 style={{ marginTop: "30px" }}>
        Global AI Model {step === 3 ? "Aggregating updates" : "Ready"}
      </h3>
    </section>
  );
}
