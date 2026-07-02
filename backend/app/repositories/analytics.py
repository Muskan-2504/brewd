"""Read-only analytics queries for the owner dashboard.

Every query runs inside the request's tenant-scoped session, so RLS restricts
the aggregates to the current tenant without an explicit tenant_id filter.
"""
from sqlalchemy import text
from sqlalchemy.orm import Session


def summary(session: Session) -> dict:
    row = session.execute(
        text("""
            SELECT
              (SELECT count(*) FROM customers)::int AS total_customers,
              (SELECT count(*) FROM customers
                 WHERE last_seen_at >= now() - interval '30 days')::int AS active_customers,
              (SELECT count(*) FROM visits)::int AS total_visits,
              (SELECT count(*) FROM visits
                 WHERE occurred_at >= date_trunc('day', now()))::int AS visits_today,
              (SELECT count(*) FROM stamp_ledger
                 WHERE entry_type = 'REDEEM')::int AS rewards_redeemed
        """)
    ).mappings().one()
    return dict(row)


def visits_by_day(session: Session, days: int) -> list[dict]:
    """One row per day for the last `days` days, gaps filled with zero."""
    rows = session.execute(
        text("""
            SELECT to_char(d, 'YYYY-MM-DD') AS date, COALESCE(v.cnt, 0)::int AS count
            FROM generate_series(
                date_trunc('day', now()) - make_interval(days => :days - 1),
                date_trunc('day', now()),
                interval '1 day'
            ) AS d
            LEFT JOIN (
                SELECT date_trunc('day', occurred_at) AS day, count(*) AS cnt
                FROM visits
                WHERE occurred_at >= date_trunc('day', now()) - make_interval(days => :days - 1)
                GROUP BY 1
            ) AS v ON v.day = d
            ORDER BY d
        """),
        {"days": days},
    ).mappings().all()
    return [dict(r) for r in rows]


def heatmap(session: Session) -> list[dict]:
    """Visit counts bucketed by day-of-week (0=Sunday) and hour (0-23)."""
    rows = session.execute(
        text("""
            SELECT EXTRACT(DOW FROM occurred_at)::int AS dow,
                   EXTRACT(HOUR FROM occurred_at)::int AS hour,
                   count(*)::int AS count
            FROM visits
            GROUP BY 1, 2
            ORDER BY 1, 2
        """)
    ).mappings().all()
    return [dict(r) for r in rows]


def churn_list(session: Session, limit: int) -> list[dict]:
    """Customers ranked by churn risk (highest first; unscored last)."""
    rows = session.execute(
        text("""
            SELECT anon_token,
                   total_visits,
                   to_char(last_seen_at, 'YYYY-MM-DD') AS last_seen,
                   churn_score,
                   churn_band
            FROM customers
            ORDER BY churn_score DESC NULLS LAST, last_seen_at ASC
            LIMIT :limit
        """),
        {"limit": limit},
    ).mappings().all()
    return [dict(r) for r in rows]
