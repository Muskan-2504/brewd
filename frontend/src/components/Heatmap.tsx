import type { HeatmapCell } from "../api/types";

const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

export function Heatmap({ cells }: { cells: HeatmapCell[] }) {
  const max = cells.reduce((m, c) => Math.max(m, c.count), 0) || 1;
  const lookup = new Map<string, number>();
  for (const c of cells) lookup.set(`${c.dow}-${c.hour}`, c.count);

  return (
    <div className="heatmap">
      {DAYS.map((day, dow) => (
        <div key={day} className="hm-row">
          <span className="hm-day">{day}</span>
          {Array.from({ length: 24 }, (_, hour) => {
            const count = lookup.get(`${dow}-${hour}`) ?? 0;
            const alpha = count === 0 ? 0.06 : 0.25 + 0.75 * (count / max);
            return (
              <span
                key={hour}
                className="hm-cell"
                title={`${day} ${hour}:00 — ${count}`}
                style={{ backgroundColor: `rgba(124, 77, 255, ${alpha})` }}
              />
            );
          })}
        </div>
      ))}
    </div>
  );
}
