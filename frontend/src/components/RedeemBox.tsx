import { useState, type FormEvent } from "react";

import { api } from "../api/client";
import type { CardState } from "../api/types";

export function RedeemBox() {
  const [token, setTokenInput] = useState("");
  const [result, setResult] = useState<CardState | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function redeem(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    try {
      setResult(await api.redeem(token));
    } catch {
      setError("Not enough stamps, or unknown customer.");
    }
  }

  return (
    <form onSubmit={redeem} className="form">
      <input
        placeholder="Customer token"
        value={token}
        onChange={(e) => setTokenInput(e.target.value)}
        required
      />
      <button className="primary" type="submit">
        Redeem
      </button>
      {result && <span className="muted">Done — {result.stamps} stamps left</span>}
      {error && <span className="error">{error}</span>}
    </form>
  );
}
