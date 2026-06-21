import { createContext, useContext, useMemo, useState, type ReactNode } from "react";

import { clearToken, getToken, setToken } from "./api/client";

interface AuthValue {
  token: string | null;
  signIn: (token: string) => void;
  signOut: () => void;
}

const AuthContext = createContext<AuthValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setTokenState] = useState<string | null>(getToken());
  const value = useMemo<AuthValue>(
    () => ({
      token,
      signIn: (t: string) => {
        setToken(t);
        setTokenState(t);
      },
      signOut: () => {
        clearToken();
        setTokenState(null);
      },
    }),
    [token],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
