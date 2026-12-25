import { useEffect, useState } from "react";
import { Activity, Database, HeartPulse, ShieldCheck, Users } from "lucide-react";
import HealthAssistant from "./components/HealthAssistant";
import MetricCard from "./components/MetricCard";
import MultiDiseasePredictor from "./components/MultiDiseasePredictor";

const API_BASE = "http://127.0.0.1:5000";
const percent = (value) => value == null ? "—" : `${value}%`;

function App() {
  const [metrics, setMetrics] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    fetch(`${API_BASE}/metrics`)
      .then((response) => { if (!response.ok) throw new Error("Could not load model metrics."); return response.json(); })
      .then(setMetrics)
      .catch(() => setError("Backend unavailable. Start the backend to see model results."));
  }, []);

  const ready = metrics?.model_ready;
  return (
    <div className="app-shell">
      <header className="topbar">
        <a href="#overview" className="brand" aria-label="FedShield AI home"><span className="brand-mark"><ShieldCheck size={20} /></span><span>FedShield <em>AI</em><small>HEALTH RESEARCH</small></span></a>
        <nav aria-label="Main navigation"><a href="#overview">Overview</a><a href="#evaluation">Evaluation</a><a href="#screening">Model inputs</a><a href="#assistant">Health guide</a></nav>
        <span className="topbar-note">Research use only</span>
      </header>
      <main className="dashboard" id="overview">
        <div className="page-heading"><div><p className="eyebrow">HEALTHCARE / RESEARCH</p><h1>Heart disease research<br /><span>grounded in real data.</span></h1><p className="intro">Explore a model trained and evaluated on the UCI Heart Disease dataset. Results are for research and education, not clinical decisions.</p></div><div className="heading-aside"><span className="aside-icon"><Activity size={19} /></span><div><strong>Model evaluation</strong><p>Results from a held-out test set.</p></div></div></div>
        {error && <p className="service-message" role="status">{error}</p>}
        {metrics && !ready && <p className="service-message" role="status">{metrics.message}</p>}
        <div className="section-heading"><div><p className="eyebrow">MODEL PERFORMANCE</p><h2>Evaluation at a glance</h2></div><span className="subtle-label">Held-out test set</span></div>
        <section className="metrics-grid" aria-label="Model evaluation metrics">
          <MetricCard title="Test accuracy" value={percent(metrics?.test_accuracy)} icon={HeartPulse} detail="Correct classifications" />
          <MetricCard title="Test recall" value={percent(metrics?.recall)} icon={Activity} detail="Positive cases identified" />
          <MetricCard title="ROC AUC" value={percent(metrics?.roc_auc)} icon={Database} detail="Test-set discrimination" />
          <MetricCard title="Dataset records" value={metrics?.dataset_size ?? "—"} icon={Users} detail="UCI Heart Disease" />
        </section>
        <div className="overview-grid" id="evaluation">
          <section className="panel"><div className="panel-heading"><div><p className="eyebrow">HELD-OUT TEST SET</p><h2>Evaluation results</h2><p>Measured after training; classification threshold 0.5.</p></div></div>
            {ready ? <><div className="evaluation-grid">{[["Precision", metrics.precision], ["Recall", metrics.recall], ["F1 score", metrics.f1], ["ROC AUC", metrics.roc_auc]].map(([label, value]) => <div key={label}><span>{label}</span><strong>{percent(value)}</strong></div>)}</div><p className="evaluation-note">Confusion matrix: {metrics.confusion_matrix[0][0]} true negatives, {metrics.confusion_matrix[0][1]} false positives, {metrics.confusion_matrix[1][0]} false negatives, {metrics.confusion_matrix[1][1]} true positives.</p></> : <p className="evaluation-note">Evaluation results are unavailable.</p>}
          </section>
          <section className="panel"><p className="eyebrow">DATA &amp; METHOD</p><h2>Training details</h2>{ready ? <div className="details-list"><p><span>Model</span><strong>{metrics.model_name}</strong></p><p><span>Training records</span><strong>{metrics.train_size}</strong></p><p><span>Test records</span><strong>{metrics.test_size}</strong></p><p><span>Train accuracy</span><strong>{percent(metrics.train_accuracy)}</strong></p><p><span>Split</span><strong>{metrics.split || "Stratified holdout"}</strong></p></div> : <p className="evaluation-note">Training details are unavailable.</p>}</section>
        </div>
        <div className="tools-intro" id="screening"><div><p className="eyebrow">RESEARCH TOOLS</p><h2>Explore the model</h2><p>Enter all model features to inspect its output and consult the health guide.</p></div></div>
        <div className="tool-sections"><MultiDiseasePredictor /><div id="assistant"><HealthAssistant /></div><section className="scope-panel"><div><p className="eyebrow">ABOUT THE DATA</p><h2>Dataset &amp; limitations</h2></div><div><p>The UCI Heart Disease data contains historical records from four sources. This is a centralised research model, not a connected hospital network or a clinically validated diagnostic tool. The model score is not a calibrated clinical risk.</p><a href="https://archive.ics.uci.edu/dataset/45/heart+disease" target="_blank" rel="noreferrer">UCI Heart Disease dataset and attribution</a></div></section></div>
        <footer><span>© 2026 FedShield AI</span><span>Research and education</span></footer>
      </main>
    </div>
  );
}
export default App;
