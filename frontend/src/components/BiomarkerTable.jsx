export default function BiomarkerTable({ biomarkers = [] }) {
  return (
    <table className="table">
      <thead>
        <tr>
          <th>Biomarker</th>
          <th>Value</th>
          <th>Reference</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {biomarkers.map((b) => (
          <tr key={b.name}>
            <td>{b.name.toUpperCase()}</td>
            <td>{b.value} {b.unit}</td>
            <td>{b.reference_range || "-"}</td>
            <td>
              <span className={`badge ${b.is_abnormal ? "high" : "low"}`}>
                {b.is_abnormal ? "Abnormal" : "Normal"}
              </span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
