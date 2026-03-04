import { Link } from "react-router-dom";

export default function LandingPage() {
  return (
    <div className="container">
      <section className="hero">
        <div>
          <h1>MedIntel AI Clinical Decision Intelligence Engine</h1>
          <p>
            Transform unstructured medical reports into actionable, explainable, and patient-friendly intelligence.
            Detect abnormalities, estimate disease risk, and support rapid clinical decisions.
          </p>
          <div style={{ display: "flex", gap: 10, marginTop: 16 }}>
            <Link className="btn btn-primary" to="/upload">Start Demo</Link>
            <a className="btn btn-secondary" href="#features">View Features</a>
          </div>
        </div>
        <div className="card panel">
          <h3 style={{ marginTop: 0 }}>3-Min Demo Flow</h3>
          <ol style={{ margin: 0, paddingLeft: 20, color: "#45617c", lineHeight: 1.8 }}>
            <li>Upload lab report</li>
            <li>Extract biomarkers and abnormalities</li>
            <li>Predict risk and explain key features</li>
            <li>Generate patient-friendly summary</li>
            <li>Store report for timeline tracking</li>
          </ol>
        </div>
      </section>
      <section id="features" className="feature-grid">
        {[
          ["Medical NLP Extraction", "Entity parsing for labs, symptoms, diagnoses, and medications."],
          ["Hybrid Risk Engine", "Rule-based alerts combined with ML disease risk prediction."],
          ["Explainable AI", "SHAP-compatible impact chart of top predictive biomarkers."],
          ["Patient Summary", "Non-alarming plain-language interpretation with recommendations."],
        ].map(([title, text]) => (
          <article key={title} className="card feature-item">
            <h4>{title}</h4>
            <p>{text}</p>
          </article>
        ))}
      </section>
    </div>
  );
}
