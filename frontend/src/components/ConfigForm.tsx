import { useEffect, useState, type FormEvent } from "react";

import { api } from "../api/client";

export function ConfigForm({ readOnly = false }: { readOnly?: boolean }) {
  const [stamps, setStamps] = useState(10);
  const [reward, setReward] = useState("Free coffee");
  const [status, setStatus] = useState<string | null>(null);

  useEffect(() => {
    api
      .getConfig()
      .then((c) => {
        setStamps(c.stamps_required);
        setReward(c.reward_description);
      })
      .catch(() => undefined);
  }, []);

  async function save(e: FormEvent) {
    e.preventDefault();
    setStatus(null);
    try {
      await api.updateConfig(stamps, reward);
      setStatus("Saved");
    } catch {
      setStatus("Could not save.");
    }
  }

  return (
    <form onSubmit={save} className="form">
      <label>
        Stamps required
        <input
          type="number"
          min={1}
          max={100}
          value={stamps}
          disabled={readOnly}
          onChange={(e) => setStamps(Number(e.target.value))}
        />
      </label>
      <label>
        Reward
        <input value={reward} disabled={readOnly} onChange={(e) => setReward(e.target.value)} />
      </label>
      {readOnly ? (
        <span className="muted tiny">Only the owner can change the loyalty rule.</span>
      ) : (
        <button className="primary" type="submit">
          Save
        </button>
      )}
      {status && <span className="muted">{status}</span>}
    </form>
  );
}
