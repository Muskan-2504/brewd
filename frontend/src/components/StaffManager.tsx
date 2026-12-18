import { useCallback, useEffect, useState, type FormEvent } from "react";

import { ApiError, api } from "../api/client";
import type { StaffMember } from "../api/types";

/** Owner-only: add, list and remove staff accounts, and set a new password
 * for a staff member who has forgotten theirs. */
export function StaffManager() {
  const [members, setMembers] = useState<StaffMember[]>([]);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState<{ ok: boolean; text: string } | null>(null);
  const [resetFor, setResetFor] = useState<string | null>(null);
  const [newPassword, setNewPassword] = useState("");

  const load = useCallback(async () => {
    try {
      setMembers(await api.listStaff());
    } catch {
      setStatus({ ok: false, text: "Could not load staff." });
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  async function add(e: FormEvent) {
    e.preventDefault();
    setStatus(null);
    try {
      await api.addStaff(email, password);
      setStatus({ ok: true, text: `Added ${email}. They log in with your café slug.` });
      setEmail("");
      setPassword("");
      await load();
    } catch (err) {
      const conflict = err instanceof ApiError && err.status === 409;
      setStatus({ ok: false, text: conflict ? "That email is already in use." : "Could not add." });
    }
  }

  async function remove(m: StaffMember) {
    if (!window.confirm(`Remove ${m.email}? They will be signed out immediately.`)) return;
    setStatus(null);
    try {
      await api.removeStaff(m.id);
      setStatus({ ok: true, text: `Removed ${m.email}.` });
      await load();
    } catch {
      setStatus({ ok: false, text: "Could not remove." });
    }
  }

  async function reset(e: FormEvent) {
    e.preventDefault();
    if (!resetFor) return;
    setStatus(null);
    try {
      await api.resetStaffPassword(resetFor, newPassword);
      setStatus({ ok: true, text: "Password updated. Share it with them in person." });
      setResetFor(null);
      setNewPassword("");
    } catch {
      setStatus({ ok: false, text: "Could not update the password." });
    }
  }

  return (
    <div className="stack">
      <ul className="staff-list">
        {members.map((m) => (
          <li key={m.id}>
            <span>
              {m.email} <span className="badge">{m.role === "OWNER" ? "Owner" : "Staff"}</span>
            </span>
            {m.role === "STAFF" && (
              <span className="row">
                <button className="ghost" onClick={() => setResetFor(m.id)}>
                  Set password
                </button>
                <button className="ghost danger" onClick={() => void remove(m)}>
                  Remove
                </button>
              </span>
            )}
          </li>
        ))}
      </ul>

      {resetFor && (
        <form onSubmit={reset} className="form">
          <label>
            New password for {members.find((m) => m.id === resetFor)?.email}
            <input
              type="password"
              minLength={8}
              maxLength={72}
              required
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
            />
          </label>
          <span className="row">
            <button className="primary" type="submit">
              Save password
            </button>
            <button className="ghost" type="button" onClick={() => setResetFor(null)}>
              Cancel
            </button>
          </span>
        </form>
      )}

      <form onSubmit={add} className="form">
        <input
          type="email"
          placeholder="Staff email"
          aria-label="Staff email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <input
          type="password"
          placeholder="Temporary password (min 8)"
          aria-label="Temporary password"
          minLength={8}
          maxLength={72}
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button className="primary" type="submit">
          Add staff member
        </button>
      </form>
      {status && <span className={status.ok ? "muted" : "error"}>{status.text}</span>}
    </div>
  );
}
