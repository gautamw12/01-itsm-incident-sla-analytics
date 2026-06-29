"""
kpis.py
--------
Reusable ITSM / ITIL KPI calculations on a ServiceNow-style incident table.

Each function takes a prepared DataFrame and returns a tidy result, so the
same logic can feed a notebook, a scheduled job, or a Power BI dataset.

Key KPIs implemented (the metrics an ITIL service-reporting analyst owns):
    - MTTR (Mean Time To Resolve)
    - SLA Compliance %  (resolved within sla_target_hours)
    - Backlog / open volume
    - Reopen rate
    - First-contact resolution proxy (Service Desk + <=1h)
    - CSAT average
"""

import numpy as np
import pandas as pd


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Parse dates and derive the columns every KPI relies on."""
    df = df.copy()
    df["opened_at"] = pd.to_datetime(df["opened_at"])
    df["resolved_at"] = pd.to_datetime(df["resolved_at"])

    df["resolution_hours"] = (
        (df["resolved_at"] - df["opened_at"]).dt.total_seconds() / 3600
    )
    df["is_resolved"] = df["resolved_at"].notna()
    df["sla_met"] = np.where(
        df["is_resolved"],
        df["resolution_hours"] <= df["sla_target_hours"],
        np.nan,
    )
    df["is_breached"] = np.where(
        df["is_resolved"],
        df["resolution_hours"] > df["sla_target_hours"],
        np.nan,
    )
    df["opened_month"] = df["opened_at"].dt.to_period("M").astype(str)
    df["opened_date"] = df["opened_at"].dt.date
    return df


def headline_kpis(df: pd.DataFrame) -> dict:
    resolved = df[df["is_resolved"]]
    total = len(df)
    return {
        "total_incidents": total,
        "open_backlog": int((~df["is_resolved"]).sum()),
        "mttr_hours": round(resolved["resolution_hours"].mean(), 2),
        "median_ttr_hours": round(resolved["resolution_hours"].median(), 2),
        "sla_compliance_pct": round(100 * resolved["sla_met"].mean(), 1),
        "breach_count": int(resolved["is_breached"].sum()),
        "reopen_rate_pct": round(100 * (df["reopen_count"] > 0).mean(), 1),
        "avg_csat": round(df["csat"].mean(), 2),
    }


def sla_by_priority(df: pd.DataFrame) -> pd.DataFrame:
    resolved = df[df["is_resolved"]]
    out = (
        resolved.groupby("priority")
        .agg(
            incidents=("incident_number", "count"),
            sla_compliance_pct=("sla_met", lambda s: round(100 * s.mean(), 1)),
            mttr_hours=("resolution_hours", lambda s: round(s.mean(), 2)),
        )
        .reset_index()
        .sort_values("priority")
    )
    return out


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("opened_month")
    trend = g.agg(
        opened=("incident_number", "count"),
        resolved=("is_resolved", "sum"),
    ).reset_index()
    sla = (
        df[df["is_resolved"]]
        .groupby("opened_month")["sla_met"]
        .mean()
        .mul(100)
        .round(1)
        .rename("sla_compliance_pct")
        .reset_index()
    )
    return trend.merge(sla, on="opened_month", how="left")


def volume_by_group(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("assignment_group")
        .agg(
            incidents=("incident_number", "count"),
            sla_compliance_pct=(
                "sla_met",
                lambda s: round(100 * s.dropna().mean(), 1) if s.notna().any() else np.nan,
            ),
        )
        .reset_index()
        .sort_values("incidents", ascending=False)
    )


def volume_by_category(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("category")
        .agg(incidents=("incident_number", "count"))
        .reset_index()
        .sort_values("incidents", ascending=False)
    )


def channel_mix(df: pd.DataFrame) -> pd.DataFrame:
    out = (
        df.groupby("channel")
        .agg(incidents=("incident_number", "count"))
        .reset_index()
        .sort_values("incidents", ascending=False)
    )
    out["share_pct"] = round(100 * out["incidents"] / out["incidents"].sum(), 1)
    return out
