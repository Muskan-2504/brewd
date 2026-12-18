import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { api } from "../api/client";
import { useAuth } from "../auth";

export function AuthPage() {
  const { signIn, expired } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [slug, setSlug] = useState("");
  const [cafeName, setCafeName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const res =
        mode === "register"
          ? await api.register(cafeName, email, password)
          : await api.login(slug, email, password);
      signIn(res.access_token);
      navigate("/dashboard");
    } catch {
      setError(mode === "register" ? "Could not create café." : "Invalid credentials.");
    }
  }

  return (
    <div className="screen narrow">
      <h1>BREWD</h1>
      <div className="tabs">
        <button className={mode === "login" ? "tab active" : "tab"} onClick={() => setMode("login")}>
          Log in
        </button>
        <button
          className={mode === "register" ? "tab active" : "tab"}
          onClick={() => setMode("register")}
        >
          Create café
        </button>
      </div>
      {expired && <p className="muted">Your session ended. Please log in again.</p>}
      <form onSubmit={submit} className="form">
        {mode === "register" ? (
          <input
            placeholder="Café name"
            value={cafeName}
            onChange={(e) => setCafeName(e.target.value)}
            required
          />
        ) : (
          <input
            placeholder="Café slug (e.g. bean-there)"
            aria-label="Café slug"
            value={slug}
            onChange={(e) => setSlug(e.target.value)}
            required
          />
        )}
        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <input
          type="password"
          placeholder="Password (min 8)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          minLength={8}
        />
        {error && <p className="error">{error}</p>}
        <button className="primary" type="submit">
          {mode === "register" ? "Create café" : "Log in"}
        </button>
      </form>
    </div>
  );
}
