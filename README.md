# IT Service Management — Incident & SLA Analytics

A ServiceNow-style **IT service-reporting** project: it ingests an incident
dataset, computes the **ITIL KPIs** a service-reporting analyst owns
(SLA compliance, MTTR, backlog, reopen rate, CSAT), and presents them through
both a **Python analysis** and a **Power BI** report with DAX measures.

> Built to mirror an ITSM digital-reporting function: consolidate operational
> metrics into one governed view, track KPIs against SLA targets, and surface
> breaches for action.

---

## Headline results (synthetic data, 6,000 incidents, 12 months)

| KPI | Value |
|-----|------:|
| Total incidents | 6,000 |
| Open backlog | 349 |
| **SLA compliance** | **72.4%** |
| MTTR | 37.1 h |
| Median time to resolve | 17.7 h |
| SLA breaches | 1,559 |
| Reopen rate | 6.6% |
| Average CSAT | 4.04 / 5 |

## Dashboard views

**SLA compliance by priority** — red bars fall below the 90% target.

![SLA compliance by priority](outputs/01_sla_compliance_by_priority.png)

**Monthly volume vs SLA compliance** — demand against service quality over time.

![Monthly volume vs SLA](outputs/02_monthly_volume_vs_sla.png)

**MTTR by priority** and **volume by assignment group**

![MTTR by priority](outputs/03_mttr_by_priority.png)
![Volume by group](outputs/04_volume_by_group.png)

**Category and intake-channel breakdown**

![Category and channel](outputs/05_category_and_channel.png)

---

## What this demonstrates (mapped to the role)

- **ServiceNow reporting & Performance Analytics** — incident, SLA, priority,
  assignment-group and channel reporting on a ServiceNow-shaped table.
- **ITIL / IT Service Management** — MTTR, SLA compliance, backlog, reopen rate.
- **Power BI** — full DAX measure set + a 2-page report build guide, including a
  KPI **data alert** on SLA compliance.
- **KPI ownership** — a single, governed `kpi_summary.csv` that feeds the report.

## How to run

```bash
pip install -r requirements.txt
python data/generate_data.py     # creates data/incidents.csv (reproducible, seed=42)
python src/analysis.py           # writes KPI tables + charts to outputs/
```

## Project structure

```
01-itsm-incident-sla-analytics/
├── data/
│   ├── generate_data.py     # synthetic ServiceNow-style incident generator
│   └── incidents.csv        # generated dataset
├── src/
│   ├── kpis.py              # reusable ITIL KPI calculations
│   └── analysis.py          # runs KPIs + renders charts
├── powerbi/
│   ├── DAX_measures.md      # DAX for every KPI + alert
│   └── BUILD_GUIDE.md       # step-by-step Power BI build
├── outputs/                 # KPI CSVs + dashboard charts
└── requirements.txt
```

## Notes
Data is **synthetic** and generated locally — no real or proprietary data is
used. The KPI logic, DAX, and report design are the transferable parts. To make
this a complete Power BI portfolio piece, follow `powerbi/BUILD_GUIDE.md`, then
add your `.pbix` and screenshots to this repo.
