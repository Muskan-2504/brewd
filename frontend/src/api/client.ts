import type {
  CardState,
  ChurnCustomer,
  DashboardSummary,
  HeatmapCell,
  LoyaltyConfig,
  RegisterResponse,
  ScanResponse,
  TokenResponse,
  VisitPoint,
} from "./types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const TOKEN_KEY = "brewd_token";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init: RequestInit = {}, auth = false): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (auth) {
    const token = getToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { ...headers, ...(init.headers as Record<string, string> | undefined) },
  });
  if (!res.ok) {
    throw new ApiError(res.status, await res.text());
  }
  return (await res.json()) as T;
}

export const api = {
  apiUrl: API_URL,
  register: (cafeName: string, email: string, password: string) =>
    request<RegisterResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ cafe_name: cafeName, email, password }),
    }),
  login: (cafeSlug: string, email: string, password: string) =>
    request<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ cafe_slug: cafeSlug, email, password }),
    }),
  scan: (slug: string, anonToken: string) =>
    request<ScanResponse>(`/scan/${slug}`, {
      method: "POST",
      body: JSON.stringify({ anon_token: anonToken }),
    }),
  card: (slug: string, anonToken: string) =>
    request<CardState>(`/scan/${slug}/card?anon_token=${encodeURIComponent(anonToken)}`),
  summary: () => request<DashboardSummary>("/dashboard/summary", {}, true),
  visits: (days: number) => request<VisitPoint[]>(`/dashboard/visits?days=${days}`, {}, true),
  heatmap: () => request<HeatmapCell[]>("/dashboard/heatmap", {}, true),
  getConfig: () => request<LoyaltyConfig>("/tenant/config", {}, true),
  updateConfig: (stampsRequired: number, rewardDescription: string) =>
    request<LoyaltyConfig>(
      "/tenant/config",
      {
        method: "PUT",
        body: JSON.stringify({
          stamps_required: stampsRequired,
          reward_description: rewardDescription,
        }),
      },
      true,
    ),
  redeem: (anonToken: string) =>
    request<CardState>(
      "/loyalty/redeem",
      { method: "POST", body: JSON.stringify({ anon_token: anonToken }) },
      true,
    ),
  churn: (limit = 50) => request<ChurnCustomer[]>(`/dashboard/churn?limit=${limit}`, {}, true),
  rescore: () => request<{ scored: number }>("/dashboard/rescore", { method: "POST" }, true),
};
