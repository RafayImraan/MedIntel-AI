import { Cell, Pie, PieChart, ResponsiveContainer } from "recharts";

const COLORS = ["#d1e7ff", "#1e73d8"];

export default function RiskGauge({ value }) {
  const safe = Math.max(0, Math.min(value, 100));
  const data = [
    { name: "remaining", value: 100 - safe },
    { name: "risk", value: safe },
  ];

  return (
    <div style={{ height: 220, position: "relative" }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            dataKey="value"
            startAngle={180}
            endAngle={0}
            innerRadius={68}
            outerRadius={96}
            stroke="none"
          >
            {data.map((entry, i) => (
              <Cell key={entry.name} fill={COLORS[i]} />
            ))}
          </Pie>
        </PieChart>
      </ResponsiveContainer>
      <div style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center", marginTop: 20 }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 28, fontWeight: 800 }}>{safe.toFixed(1)}%</div>
          <div style={{ color: "#5a6f86" }}>Estimated Risk</div>
        </div>
      </div>
    </div>
  );
}
