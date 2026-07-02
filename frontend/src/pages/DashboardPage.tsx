import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { api } from "../api/client";
import type { ChurnCustomer, DashboardSummary, HeatmapCell, VisitPoint } from "../api/types";
import { useAuth } from "../auth";
import { CafeQr } from "../components/CafeQr";
import { ChurnList } from "../components/ChurnList";
import { ConfigForm } from "../components/ConfigForm";
import { Heatmap } from "../components/Heatmap";
import { RedeemBox } from "../components/RedeemBox";
import { SummaryCards } from "../components/SummaryCards";
import { VisitsChart } from "../components/VisitsChart";

export function DashboardPage() {
  const { signOut } = useAuth();
  const navigate = useNavigate();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [visits, setVisits] = useState<VisitPoint[]>([]);
  const [heatmap, setHeatmap] = useState<HeatmapCell[]>([]);
  const [churn, setChurn] = useState<ChurnCustomer[]>([]);
  const [scoring, setScoring] = useState(false);

  const signOutAndRedirect = useCallback(() => {
    signOut();
    navigate("/login");
  }, [navigate, signOut]);

  const load = useCallback(async () => {
    try {
      const [s, v, h, c] = await Promise.all([
        api.summary(),
        api.visits(30),
        api.heatmap(),
        api.churn(),
      ]);
      setSummary(s);
      setVisits(v);
      setHeatmap(h);
      setChurn(c);
    } catch {
      signOutAndRedirect();
    }
  }, [signOutAndRedirect]);

  async function rescore() {
    setScoring(true);
    try {
      await api.rescore();
      setChurn(await api.churn());
    } finally {
      setScoring(false);
    }
  }

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <div className="dashboard">
      <header className="topbar">
        <h1>BREWD dashboard</h1>
        <button className="ghost" onClick={signOutAndRedirect}>
          Sign out
        </button>
      </header>

      {summary && <SummaryCards summary={summary} />}

      <div className="grid2">
        <section className="panel">
          <h2>Visits (last 30 days)</h2>
          <VisitsChart data={visits} />
        </section>
        <section className="panel">
          <h2>Busy times</h2>
          <Heatmap cells={heatmap} />
        </section>
      </div>

      <div className="grid2">
        <section className="panel">
          <h2>Loyalty rule</h2>
          <ConfigForm />
        </section>
        <section className="panel">
          <h2>Redeem a reward</h2>
          <RedeemBox />
        </section>
      </div>

      <section className="panel">
        <div className="panel-head">
          <h2>Churn risk</h2>
          <button className="ghost" onClick={() => void rescore()} disabled={scoring}>
            {scoring ? "Scoring…" : "Re-score"}
          </button>
        </div>
        <ChurnList customers={churn} />
      </section>

      <section className="panel">
        <h2>Your café QR code</h2>
        <CafeQr />
      </section>
    </div>
  );
}
