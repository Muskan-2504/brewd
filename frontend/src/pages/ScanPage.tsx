import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { api } from "../api/client";
import type { ScanResponse } from "../api/types";
import { StampCard } from "../components/StampCard";

const ANON_KEY = "brewd_anon";

function deviceToken(): string {
  let token = localStorage.getItem(ANON_KEY);
  if (!token) {
    token = crypto.randomUUID();
    localStorage.setItem(ANON_KEY, token);
  }
  return token;
}

export function ScanPage() {
  const { slug = "" } = useParams();
  const [state, setState] = useState<ScanResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const collect = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      setState(await api.scan(slug, deviceToken()));
    } catch {
      setError("Could not reach this café.");
    } finally {
      setBusy(false);
    }
  }, [slug]);

  useEffect(() => {
    void collect();
  }, [collect]);

  return (
    <div className="screen narrow">
      <h1>☕ {slug}</h1>
      {error && <p className="error">{error}</p>}
      {state && <StampCard state={state} />}
      {state && !state.earned && <p className="muted">Already counted — come back later for the next stamp.</p>}
      <button className="primary" onClick={() => void collect()} disabled={busy}>
        {busy ? "…" : "Collect a stamp"}
      </button>
      <p className="tiny muted">No sign-up. No personal details. Just coffee.</p>
    </div>
  );
}
