import type { ChurnCustomer } from "../api/types";

const COLORS: Record<string, string> = {
  high: "#e5484d",
  medium: "#f5a623",
  low: "#30a46c",
};

export function ChurnList({ customers }: { customers: ChurnCustomer[] }) {
  if (customers.length === 0) return <p className="muted">No customers yet.</p>;
  return (
    <table className="churn">
      <thead>
        <tr>
          <th>Customer</th>
          <th>Visits</th>
          <th>Last seen</th>
          <th>Risk</th>
        </tr>
      </thead>
      <tbody>
        {customers.map((c) => (
          <tr key={c.anon_token}>
            <td className="mono">{c.anon_token.slice(0, 8)}</td>
            <td>{c.total_visits}</td>
            <td>{c.last_seen}</td>
            <td>
              {c.churn_band ? (
                <span className="risk" style={{ background: COLORS[c.churn_band] ?? "#999" }}>
                  {c.churn_band}
                  {c.churn_score != null ? ` ${Math.round(c.churn_score * 100)}%` : ""}
                </span>
              ) : (
                <span className="muted">unscored</span>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
