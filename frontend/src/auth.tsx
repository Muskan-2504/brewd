import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import { UNAUTHORIZED_EVENT, clearToken, getToken, setToken, tokenExpiry } from "./api/client";

interface AuthValue {
  token: string | null;
  /** True when the last sign-out happened because the session ran out. */
  expired: boolean;
  signIn: (token: string) => void;
  signOut: () => void;
}

const AuthContext = createContext<AuthValue | undefined>(undefined);

/** The stored token if it is still valid. Pure (no side effects), because
 * React may call state initializers twice in development. */
function readStoredToken(): { token: string | null; expired: boolean } {
  const t = getToken();
  if (!t) return { token: null, expired: false };
  const exp = tokenExpiry(t);
  if (exp !== null && exp <= Date.now()) return { token: null, expired: true };
  return { token: t, expired: false };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [initial] = useState(readStoredToken);
  const [token, setTokenState] = useState<string | null>(initial.token);
  const [expired, setExpired] = useState(initial.expired);

  // Drop a token that had already expired before the page loaded.
  useEffect(() => {
    if (initial.expired) clearToken();
  }, [initial.expired]);

  const expire = useCallback(() => {
    clearToken();
    setTokenState(null);
    setExpired(true);
  }, []);

  // Any authenticated call that comes back 401 signs the user out.
  useEffect(() => {
    window.addEventListener(UNAUTHORIZED_EVENT, expire);
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, expire);
  }, [expire]);

  // Sign out on the dot when the token expires, rather than on the next failure.
  useEffect(() => {
    if (!token) return;
    const exp = tokenExpiry(token);
    if (exp === null) return;
    const id = window.setTimeout(expire, Math.max(0, exp - Date.now()));
    return () => window.clearTimeout(id);
  }, [token, expire]);

  const value = useMemo<AuthValue>(
    () => ({
      token,
      expired,
      signIn: (t: string) => {
        setToken(t);
        setTokenState(t);
        setExpired(false);
      },
      signOut: () => {
        clearToken();
        setTokenState(null);
        setExpired(false);
      },
    }),
    [token, expired],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
