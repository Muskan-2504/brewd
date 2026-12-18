export interface CardState {
  anon_token: string;
  stamps: number;
  stamps_required: number;
  reward_available: boolean;
  reward_description: string;
}

export interface ScanResponse extends CardState {
  earned: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterResponse extends TokenResponse {
  cafe_slug: string;
}

export interface DashboardSummary {
  total_customers: number;
  active_customers: number;
  total_visits: number;
  visits_today: number;
  rewards_redeemed: number;
}

export interface VisitPoint {
  date: string;
  count: number;
}

export interface HeatmapCell {
  dow: number;
  hour: number;
  count: number;
}

export interface LoyaltyConfig {
  stamps_required: number;
  reward_description: string;
}

export interface ChurnCustomer {
  anon_token: string;
  total_visits: number;
  last_seen: string;
  churn_score: number | null;
  churn_band: string | null;
}


export interface Me {
  user_id: string;
  tenant_id: string;
  role: "OWNER" | "STAFF";
}

export interface StaffMember {
  id: string;
  email: string;
  role: "OWNER" | "STAFF";
  created_at: string;
}
