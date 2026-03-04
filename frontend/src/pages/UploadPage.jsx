import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { uploadFile } from "../services/api";

export default function UploadPage() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  async function onSubmit(e) {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    try {
      const uploaded = await uploadFile(file);
      navigate("/dashboard", { state: uploaded });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container">
      <div className="card upload-wrap">
        <h2 style={{ marginTop: 0 }}>Upload Medical Report</h2>
        <p style={{ color: "#5a6f86" }}>
          Accepted formats: PDF, TXT, MD, CSV. Processing includes extraction, risk prediction, and patient summary.
        </p>
        <form onSubmit={onSubmit} style={{ display: "flex", gap: 10, flexWrap: "wrap", marginTop: 16 }}>
          <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          <button className="btn btn-primary" type="submit" disabled={!file || loading}>
            {loading ? "Processing..." : "Upload and Analyze"}
          </button>
        </form>
      </div>
    </div>
  );
}
