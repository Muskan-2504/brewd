import type { CardState } from "../api/types";

export function StampCard({ state }: { state: CardState }) {
  const dots = Array.from({ length: state.stamps_required }, (_, i) => i < state.stamps);
  return (
    <div className="card">
      <div className="dots">
        {dots.map((filled, i) => (
          <span key={i} className={filled ? "dot on" : "dot"} />
        ))}
      </div>
      <p className="big">
        {state.stamps} / {state.stamps_required}
      </p>
      {state.reward_available ? (
        <p className="reward">🎉 Reward ready: {state.reward_description}</p>
      ) : (
        <p className="muted">Reward: {state.reward_description}</p>
      )}
    </div>
  );
}
