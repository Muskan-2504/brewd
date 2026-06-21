import { useEffect, useState, type FormEvent } from "react";

import { api } from "../api/client";

export function ConfigForm() {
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
      setStatus("Only owners can change this");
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
          onChange={(e) => setStamps(Number(e.target.value))}
        />
      </label>
      <label>
        Reward
        <input value={reward} onChange={(e) => setReward(e.target.value)} />
      </label>
      <button className="primary" type="submit">
        Save
      </button>
      {status && <span className="muted">{status}</span>}
    </form>
  );
}
