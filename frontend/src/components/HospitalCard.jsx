import { Building2 } from "lucide-react";

export default function HospitalCard({ name, accuracy, status }) {
  return (
    <article className="hospital-card">
      <div className="hospital-top"><span className="hospital-icon"><Building2 size={19} /></span><span className="status"><i />{status}</span></div>
      <h3>{name}</h3><p>Local model accuracy</p>
      <div className="hospital-bottom"><strong>{accuracy}</strong><span>Training locally</span></div>
      <div className="hospital-track"><span style={{ width: accuracy }} /></div>
    </article>
  );
}
