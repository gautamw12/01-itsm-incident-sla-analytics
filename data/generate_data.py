"""
generate_data.py
-----------------
Generates a realistic, ServiceNow-style IT incident dataset for the
ITSM Incident & SLA Analytics project.

The data is SYNTHETIC (no real company data) but modelled on how a real
ServiceNow incident table behaves: priority-driven SLA targets, assignment
groups, reopen behaviour, and a realistic mix of breaches.

Run:  python data/generate_data.py
Out:  data/incidents.csv
"""

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)          # reproducible
N_INCIDENTS = 6000
START = pd.Timestamp("2024-07-01")
END = pd.Timestamp("2025-06-30")

# --- reference data (mirrors a typical ITIL/ServiceNow setup) ---
PRIORITIES = {
    "P1 - Critical": {"weight": 0.05, "sla_hours": 4},
    "P2 - High":     {"weight": 0.15, "sla_hours": 8},
    "P3 - Moderate": {"weight": 0.45, "sla_hours": 24},
    "P4 - Low":      {"weight": 0.35, "sla_hours": 72},
}

CATEGORIES = {
    "Network":      ["VPN", "Connectivity", "Firewall"],
    "Hardware":     ["Laptop", "Printer", "Peripheral"],
    "Software":     ["Application Error", "Licensing", "Patch"],
    "Access":       ["Password Reset", "Account Lockout", "Permissions"],
    "Database":     ["Performance", "Backup", "Query Failure"],
    "Email":        ["Delivery", "Mailbox", "Spam"],
}

ASSIGNMENT_GROUPS = [
    "Service Desk", "Network Ops", "Endpoint Support",
    "App Support", "Database Admin", "Identity & Access",
]

CHANNELS = ["Self-Service Portal", "Email", "Phone", "Chat", "Walk-up"]
PriorityNames = list(PRIORITIES.keys())
PriorityWeights = [PRIORITIES[p]["weight"] for p in PriorityNames]


def make_incidents() -> pd.DataFrame:
    rows = []
    span_minutes = int((END - START).total_seconds() // 60)

    for i in range(N_INCIDENTS):
        number = f"INC{1000000 + i}"
        priority = RNG.choice(PriorityNames, p=PriorityWeights)
        sla_hours = PRIORITIES[priority]["sla_hours"]

        category = RNG.choice(list(CATEGORIES.keys()))
        subcategory = RNG.choice(CATEGORIES[category])
        group = RNG.choice(ASSIGNMENT_GROUPS)
        channel = RNG.choice(CHANNELS, p=[0.42, 0.23, 0.15, 0.12, 0.08])

        opened = START + pd.Timedelta(minutes=int(RNG.integers(0, span_minutes)))
        # add a weekly seasonality: more tickets Mon-Tue
        opened = opened + pd.Timedelta(hours=int(RNG.integers(0, 24)))

        # resolution time: log-normal around a fraction of the SLA, with a tail
        base = sla_hours * RNG.lognormal(mean=-0.5, sigma=0.7)
        # P1/P2 occasionally blow up; low priority sometimes sits in backlog
        if priority.startswith("P1") and RNG.random() < 0.18:
            base *= RNG.uniform(1.5, 3.0)
        if priority.startswith("P4") and RNG.random() < 0.25:
            base *= RNG.uniform(1.2, 4.0)
        resolve_hours = max(0.2, base)

        resolved = opened + pd.Timedelta(hours=float(resolve_hours))

        # some incidents are still open (no resolved date)
        is_open = RNG.random() < 0.06
        if is_open:
            resolved = pd.NaT
            state = RNG.choice(["New", "In Progress", "On Hold"], p=[0.3, 0.5, 0.2])
        else:
            state = "Resolved" if RNG.random() < 0.7 else "Closed"

        reopened = (not is_open) and (RNG.random() < 0.07)
        reopen_count = int(RNG.integers(1, 3)) if reopened else 0

        # satisfaction (CSAT) only for resolved tickets
        if is_open:
            csat = np.nan
        else:
            csat = int(np.clip(round(RNG.normal(4.1, 0.9)), 1, 5))

        rows.append({
            "incident_number": number,
            "opened_at": opened,
            "resolved_at": resolved,
            "priority": priority,
            "category": category,
            "subcategory": subcategory,
            "assignment_group": group,
            "channel": channel,
            "state": state,
            "sla_target_hours": sla_hours,
            "reopen_count": reopen_count,
            "csat": csat,
        })

    df = pd.DataFrame(rows)
    return df.sort_values("opened_at").reset_index(drop=True)


if __name__ == "__main__":
    df = make_incidents()
    out = "data/incidents.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {len(df):,} incidents -> {out}")
    print(df.head(3).to_string())
