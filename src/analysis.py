"""
analysis.py
------------
Runs the full ITSM analysis end to end:
  1. loads the incident data
  2. computes every KPI from kpis.py
  3. writes a tidy kpi_summary.csv (the table that would feed Power BI)
  4. renders dashboard-style charts to outputs/

Run:  python src/analysis.py
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")                       # headless rendering
import matplotlib.pyplot as plt
import pandas as pd

sys.path.append(os.path.dirname(__file__))
import kpis as K

DATA = "data/incidents.csv"
OUT = "outputs"

# --- a clean, consistent chart style (no seaborn dependency) ---
NAVY = "#1F3864"
BLUE = "#2E75B6"
TEAL = "#2C9C8F"
AMBER = "#E0A458"
RED = "#C0504D"
GREY = "#7F7F7F"
plt.rcParams.update({
    "figure.dpi": 120,
    "font.size": 10,
    "axes.edgecolor": "#CCCCCC",
    "axes.grid": True,
    "grid.color": "#EEEEEE",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  chart -> {path}")


def main():
    os.makedirs(OUT, exist_ok=True)
    df = K.prepare(pd.read_csv(DATA))

    # ---- 1. headline KPI summary ----
    head = K.headline_kpis(df)
    print("\nHeadline KPIs")
    for k, v in head.items():
        print(f"  {k:>22}: {v}")
    pd.DataFrame([head]).to_csv(os.path.join(OUT, "kpi_summary.csv"), index=False)

    by_priority = K.sla_by_priority(df)
    trend = K.monthly_trend(df)
    by_group = K.volume_by_group(df)
    by_cat = K.volume_by_category(df)
    chan = K.channel_mix(df)

    by_priority.to_csv(os.path.join(OUT, "sla_by_priority.csv"), index=False)
    trend.to_csv(os.path.join(OUT, "monthly_trend.csv"), index=False)

    # ---- 2. SLA compliance by priority ----
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = [RED if v < 90 else TEAL for v in by_priority["sla_compliance_pct"]]
    ax.bar(by_priority["priority"], by_priority["sla_compliance_pct"], color=colors)
    ax.axhline(90, ls="--", color=GREY, lw=1, label="90% SLA target")
    ax.set_ylim(0, 100)
    ax.set_ylabel("SLA compliance (%)")
    ax.set_title("SLA Compliance by Priority", color=NAVY, weight="bold")
    for i, v in enumerate(by_priority["sla_compliance_pct"]):
        ax.text(i, v + 1.5, f"{v}%", ha="center", fontsize=9)
    ax.legend(frameon=False)
    save(fig, "01_sla_compliance_by_priority.png")

    # ---- 3. Monthly volume + SLA trend (dual axis) ----
    fig, ax1 = plt.subplots(figsize=(9, 4))
    ax1.bar(trend["opened_month"], trend["opened"], color=BLUE, alpha=0.85, label="Opened")
    ax1.set_ylabel("Incidents opened", color=BLUE)
    ax1.tick_params(axis="x", rotation=45)
    ax2 = ax1.twinx()
    ax2.plot(trend["opened_month"], trend["sla_compliance_pct"],
             color=NAVY, marker="o", lw=2, label="SLA %")
    ax2.set_ylabel("SLA compliance (%)", color=NAVY)
    ax2.set_ylim(60, 100)
    ax2.grid(False)
    ax1.set_title("Monthly Incident Volume vs SLA Compliance", color=NAVY, weight="bold")
    save(fig, "02_monthly_volume_vs_sla.png")

    # ---- 4. MTTR by priority ----
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(by_priority["priority"], by_priority["mttr_hours"], color=NAVY)
    ax.set_xlabel("Mean time to resolve (hours)")
    ax.set_title("MTTR by Priority", color=NAVY, weight="bold")
    for i, v in enumerate(by_priority["mttr_hours"]):
        ax.text(v + 0.3, i, f"{v}h", va="center", fontsize=9)
    save(fig, "03_mttr_by_priority.png")

    # ---- 5. Volume by assignment group ----
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(by_group["assignment_group"], by_group["incidents"], color=TEAL)
    ax.set_ylabel("Incidents")
    ax.set_title("Incident Volume by Assignment Group", color=NAVY, weight="bold")
    ax.tick_params(axis="x", rotation=30)
    save(fig, "04_volume_by_group.png")

    # ---- 6. Category breakdown + channel mix ----
    fig, (axa, axb) = plt.subplots(1, 2, figsize=(11, 4))
    axa.bar(by_cat["category"], by_cat["incidents"], color=AMBER)
    axa.set_title("Incidents by Category", color=NAVY, weight="bold")
    axa.tick_params(axis="x", rotation=30)
    axb.pie(chan["incidents"], labels=chan["channel"], autopct="%1.0f%%",
            colors=[NAVY, BLUE, TEAL, AMBER, GREY], startangle=90,
            wedgeprops={"edgecolor": "white"})
    axb.set_title("Intake Channel Mix", color=NAVY, weight="bold")
    save(fig, "05_category_and_channel.png")

    print("\nDone. KPI tables + 5 charts written to ./outputs/")


if __name__ == "__main__":
    main()
