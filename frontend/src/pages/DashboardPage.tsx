import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { api } from "../api/client";
import type { ChurnCustomer, DashboardSummary, HeatmapCell, Me, VisitPoint } from "../api/types";
import { useAuth } from "../auth";
import { CafeQr } from "../components/CafeQr";
import { ChangePasswordForm } from "../components/ChangePasswordForm";
import { ChurnList } from "../components/ChurnList";
import { ConfigForm } from "../components/ConfigForm";
import { Heatmap } from "../components/Heatmap";
import { RedeemBox } from "../components/RedeemBox";
import { StaffManager } from "../components/StaffManager";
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
  const [me, setMe] = useState<Me | null>(null);
  const [error, setError] = useState<string | null>(null);

  const signOutAndRedirect = useCallback(() => {
    signOut();
    navigate("/login");
  }, [navigate, signOut]);

  const load = useCallback(async () => {
    try {
      const [m, s, v, h, c] = await Promise.all([
        api.me(),
        api.summary(),
        api.visits(30),
        api.heatmap(),
        api.churn(),
      ]);
      setMe(m);
      setSummary(s);
      setVisits(v);
      setHeatmap(h);
      setChurn(c);
      setError(null);
    } catch {
      // A 401 signs the user out globally (see AuthProvider); anything else
      // is a load failure worth showing rather than a reason to log out.
      setError("Could not load the dashboard. Check your connection and refresh.");
    }
  }, []);

  async function rescore() {
    setScoring(true);
    try {
      await api.rescore();
      setChurn(await api.churn());
    } catch {
      setError("Re-scoring failed. Try again in a moment.");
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
        <span className="row">
          <h1>BREWD dashboard</h1>
          {me && <span className="badge">{me.role === "OWNER" ? "Owner" : "Staff"}</span>}
        </span>
        <button className="ghost" onClick={signOutAndRedirect}>
          Sign out
        </button>
      </header>

      {error && <p className="error">{error}</p>}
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
          <ConfigForm readOnly={me?.role !== "OWNER"} />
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

      <div className="grid2">
        {me?.role === "OWNER" && (
          <section className="panel">
            <h2>Staff</h2>
            <StaffManager />
          </section>
        )}
        <section className="panel">
          <h2>Your password</h2>
          <ChangePasswordForm />
        </section>
      </div>
    </div>
  );
}
