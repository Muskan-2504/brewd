import { useState, type FormEvent } from "react";

import { ApiError, api } from "../api/client";

export function ChangePasswordForm() {
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [status, setStatus] = useState<{ ok: boolean; text: string } | null>(null);

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (next !== confirm) {
      setStatus({ ok: false, text: "The new passwords don't match." });
      return;
    }
    setStatus(null);
    try {
      await api.changePassword(current, next);
      setStatus({ ok: true, text: "Password changed." });
      setCurrent("");
      setNext("");
      setConfirm("");
    } catch (err) {
      const wrong = err instanceof ApiError && err.status === 400;
      setStatus({
        ok: false,
        text: wrong ? "Current password is incorrect." : "Could not change the password.",
      });
    }
  }

  return (
    <form onSubmit={submit} className="form">
      <input
        type="password"
        placeholder="Current password"
        aria-label="Current password"
        required
        value={current}
        onChange={(e) => setCurrent(e.target.value)}
      />
      <input
        type="password"
        placeholder="New password (min 8)"
        aria-label="New password"
        minLength={8}
        maxLength={72}
        required
        value={next}
        onChange={(e) => setNext(e.target.value)}
      />
      <input
        type="password"
        placeholder="Repeat new password"
        aria-label="Repeat new password"
        minLength={8}
        maxLength={72}
        required
        value={confirm}
        onChange={(e) => setConfirm(e.target.value)}
      />
      <button className="primary" type="submit">
        Change password
      </button>
      {status && <span className={status.ok ? "muted" : "error"}>{status.text}</span>}
    </form>
  );
}
