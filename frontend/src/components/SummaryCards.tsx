import type { DashboardSummary } from "../api/types";

const LABELS: [keyof DashboardSummary, string][] = [
  ["total_customers", "Customers"],
  ["active_customers", "Active (30d)"],
  ["total_visits", "Visits"],
  ["visits_today", "Today"],
  ["rewards_redeemed", "Rewards"],
];

export function SummaryCards({ summary }: { summary: DashboardSummary }) {
  return (
    <div className="cards">
      {LABELS.map(([key, label]) => (
        <div key={key} className="stat">
          <span className="value">{summary[key]}</span>
          <span className="label">{label}</span>
        </div>
      ))}
    </div>
  );
}
