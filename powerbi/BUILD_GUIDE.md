# Power BI Build Guide — ITSM Incident & SLA Analytics

This guide turns the prepared data into a 2-page Power BI report in ~30 minutes.
The Python side already proves the KPI logic; this is the presentation layer that
a service-reporting analyst would publish to stakeholders.

## 1. Get data
- **Home → Get data → Text/CSV** → select `data/incidents.csv`.
- In **Power Query**, set data types: `opened_at`/`resolved_at` → Date/Time,
  `sla_target_hours`/`reopen_count`/`csat` → Whole/Decimal number.
- Add the `Resolution Hours` and `SLA Met` columns (see `DAX_measures.md`),
  or create them in Power Query.

## 2. Model
- Create a **Calendar** table:
  `Calendar = CALENDAR ( MIN(Incidents[opened_at]), MAX(Incidents[opened_at]) )`
- Relate `Calendar[Date]` → `Incidents[opened_at]` (single direction, 1-to-many).
- Mark `Calendar` as a date table.
- Create a blank **`_Measures`** table and add every measure from `DAX_measures.md`.

## 3. Page 1 — Executive Overview
- **KPI cards (top row):** Total Incidents, Open Backlog, SLA Compliance %,
  MTTR (Hours), Reopen Rate %, Average CSAT.
- Conditional formatting on the SLA card font colour → `SLA Status Colour`.
- **Clustered column + line (combo):** Incidents opened by month with
  SLA Compliance % on the secondary axis.
- **Bar:** SLA Compliance % by `priority` with a 90% target line.
- **Slicers:** `priority`, `assignment_group`, `Calendar[Date]`.

## 4. Page 2 — Operational Detail
- **Bar:** Incident volume by `assignment_group`.
- **Treemap / bar:** Incidents by `category` and `subcategory` (drill-down).
- **Donut:** Intake `channel` mix.
- **Matrix:** rows = `assignment_group`, values = Total Incidents,
  SLA Compliance %, MTTR — with data bars.
- **Table:** worst breaches (filter `SLA Met = 0`, sort by Resolution Hours desc).

## 5. Publish & automate
- **Publish** to the Power BI Service.
- Configure **Scheduled refresh** (daily).
- Add a **Data alert** on the SLA Compliance % card (< 90%).
- Pin the executive cards to a **Dashboard** for leadership.

## Reference screenshots
After you build it, drop PNG exports into `outputs/powerbi_screenshots/` and
embed them at the top of the project README — recruiters look for the visuals.
The matplotlib charts in `outputs/` mirror the intended layout.
