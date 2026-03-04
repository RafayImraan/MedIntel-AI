import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api/v1";

export async function uploadFile(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await axios.post(`${API_BASE}/upload`, form);
  return data;
}

export async function extractEntities(text) {
  const { data } = await axios.post(`${API_BASE}/extract`, { text });
  return data;
}

export async function predictRisk(structured_entities) {
  const { data } = await axios.post(`${API_BASE}/predict`, { structured_entities });
  return data;
}

export async function generateSummary(payload) {
  const { data } = await axios.post(`${API_BASE}/summary`, payload);
  return data;
}

export async function saveReport(payload) {
  const { data } = await axios.post(`${API_BASE}/reports`, payload);
  return data;
}

export async function getTimeline(patientId) {
  const { data } = await axios.get(`${API_BASE}/reports/${patientId}/timeline`);
  return data;
}

export function exportReportUrl(reportId, format = "pdf") {
  return `${API_BASE}/reports/export/${reportId}?format=${format}`;
}
