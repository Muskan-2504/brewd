import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import type { VisitPoint } from "../api/types";

export function VisitsChart({ data }: { data: VisitPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={data} margin={{ top: 8, right: 12, bottom: 0, left: -20 }}>
        <XAxis dataKey="date" tick={{ fontSize: 10 }} interval={6} />
        <YAxis allowDecimals={false} tick={{ fontSize: 10 }} />
        <Tooltip />
        <Line type="monotone" dataKey="count" stroke="#7c4dff" strokeWidth={2} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}
