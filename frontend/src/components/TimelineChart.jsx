import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function TimelineChart({ timeline = [] }) {
  const data = timeline.map((item, idx) => ({
    index: idx + 1,
    risk: Number((item.risk_probability || 0).toFixed(2)),
    hba1c: item.hba1c,
  }));

  return (
    <div style={{ height: 240 }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <XAxis dataKey="index" label={{ value: "Report #", position: "insideBottom", dy: 10 }} />
          <YAxis domain={[0, 100]} />
          <Tooltip />
          <Line type="monotone" dataKey="risk" stroke="#1e73d8" strokeWidth={3} dot={{ r: 4 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
