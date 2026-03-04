import { useEffect, useMemo, useState } from "react";
import { useLocation } from "react-router-dom";
import BiomarkerTable from "../components/BiomarkerTable";
import FeatureChart from "../components/FeatureChart";
import RiskGauge from "../components/RiskGauge";
import TimelineChart from "../components/TimelineChart";
import {
  exportReportUrl,
  extractEntities,
  generateSummary,
  getTimeline,
  predictRisk,
  saveReport,
} from "../services/api";

export default function DashboardPage() {
  const location = useLocation();
  const text = location.state?.text_preview || "";
  const filePath = location.state?.file_path || "manual-input";
  const patientId = location.state?.patient_id || "pt-demo-001";

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [structured, setStructured] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [abnormal, setAbnormal] = useState(null);
  const [explanation, setExplanation] = useState(null);
  const [summary, setSummary] = useState("");
  const [timeline, setTimeline] = useState([]);
  const [savedReportId, setSavedReportId] = useState(null);

  useEffect(() => {
    async function runPipeline() {
      if (!text) {
        const existing = await getTimeline(patientId).catch(() => ({ timeline: [] }));
        setTimeline(existing.timeline || []);
        setLoading(false);
        return;
      }

      try {
        const extractRes = await extractEntities(text);
        const structuredEntities = extractRes.structured_entities;
        setStructured(structuredEntities);

        const predictRes = await predictRisk(structuredEntities);
        setPrediction(predictRes.prediction);
        setAbnormal(predictRes.abnormal_findings);
        setExplanation(predictRes.explanation);

        const summaryRes = await generateSummary({
          structured_entities: structuredEntities,
          abnormal_findings: predictRes.abnormal_findings,
          prediction: predictRes.prediction,
        });
        setSummary(summaryRes.patient_summary);

        const saved = await saveReport({
          patient_id: patientId,
          source_file: filePath,
          extracted_text: text,
          structured_entities: structuredEntities,
          abnormal_findings: predictRes.abnormal_findings,
          prediction: predictRes.prediction,
          summary: summaryRes.patient_summary,
        });
        setSavedReportId(saved.id);

        const timelineRes = await getTimeline(patientId);
        setTimeline(timelineRes.timeline || []);
      } catch (e) {
        setError(e?.response?.data?.detail || "Pipeline failed.");
      } finally {
        setLoading(false);
      }
    }

    runPipeline();
  }, [text, filePath, patientId]);

  const riskClass = useMemo(() => {
    const value = prediction?.risk_category?.toLowerCase() || "low";
    if (value.includes("high")) return "high";
    if (value.includes("moderate")) return "moderate";
    return "low";
  }, [prediction]);

  const topDrivers = (explanation?.values || []).slice(0, 3);

  if (loading) {
    return (
      <div className="container">
        <div className="card panel" style={{ marginTop: 20 }}>
          Running AI pipeline: parsing report, detecting abnormalities, predicting risk, and generating summary.
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container">
        <div className="card panel" style={{ marginTop: 20, color: "#cb3a31" }}>{error}</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="results-grid">
        <div className="card panel">
          <h3 className="section-title">Extracted Biomarkers</h3>
          <BiomarkerTable biomarkers={structured?.biomarkers || []} />
        </div>
        <div className="card panel">
          <h3 className="section-title">Risk Score</h3>
          <RiskGauge value={prediction?.risk_probability || 0} />
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 10 }}>
            <span className={`badge ${riskClass}`}>{prediction?.risk_category}</span>
            <span style={{ color: "#5a6f86" }}>Confidence {prediction?.confidence?.toFixed(1)}%</span>
          </div>
          <div className="driver-row">
            {topDrivers.map((d) => (
              <div key={d.feature} className="driver-card" title="Top contributor to current risk score">
                <strong>{d.feature.toUpperCase()}</strong>
                <span>{Number((d.impact ?? d.importance ?? 0).toFixed(3))}</span>
              </div>
            ))}
          </div>
          {!!savedReportId && (
            <div style={{ marginTop: 12, display: "flex", gap: 8 }}>
              <a className="btn btn-secondary" href={exportReportUrl(savedReportId, "pdf")}>Export PDF</a>
              <a className="btn btn-secondary" href={exportReportUrl(savedReportId, "csv")}>Export CSV</a>
            </div>
          )}
        </div>
      </div>

      <div className="results-grid">
        <div className="card panel">
          <h3 className="section-title">Explainable AI ({explanation?.method || "feature_importance"})</h3>
          <FeatureChart values={explanation?.values?.slice(0, 7) || []} />
        </div>
        <div className="card panel">
          <h3 className="section-title">Abnormality Alerts</h3>
          <ul style={{ margin: 0, paddingLeft: 18, color: "#3d546c", lineHeight: 1.7 }}>
            {(abnormal?.rules_triggered || []).map((rule) => (
              <li key={rule}>{rule}</li>
            ))}
          </ul>
        </div>
      </div>

      <div className="card panel" style={{ marginBottom: 14 }}>
        <h3 className="section-title">Risk Timeline</h3>
        <TimelineChart timeline={timeline} />
      </div>

      <div className="card summary" style={{ marginBottom: 24 }}>
        <h3 className="section-title">Patient-Friendly Summary</h3>
        <p>{summary}</p>
      </div>
    </div>
  );
}
