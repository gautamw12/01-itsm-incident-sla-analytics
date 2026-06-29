# DAX Measures — ITSM Incident & SLA Analytics

These are the measures used to reproduce the Python KPIs inside a Power BI
report. Import `data/incidents.csv` (or the cleaned export), then create a
measures table and paste each measure.

> All measures assume a fact table named **`Incidents`** and a date dimension
> **`Calendar`** related on `Incidents[opened_at]`.

---

## Core helper columns (Power Query or calculated column)

```DAX
-- Calculated column: resolution time in hours
Resolution Hours =
DATEDIFF ( Incidents[opened_at], Incidents[resolved_at], MINUTE ) / 60

-- Calculated column: SLA met flag (1 met, 0 breached, blank if open)
SLA Met =
IF (
    NOT ISBLANK ( Incidents[resolved_at] ),
    IF ( Incidents[Resolution Hours] <= Incidents[sla_target_hours], 1, 0 )
)
```

## Volume & backlog

```DAX
Total Incidents = COUNTROWS ( Incidents )

Resolved Incidents =
CALCULATE ( [Total Incidents], NOT ISBLANK ( Incidents[resolved_at] ) )

Open Backlog =
CALCULATE ( [Total Incidents], ISBLANK ( Incidents[resolved_at] ) )
```

## SLA compliance

```DAX
SLA Compliance % =
DIVIDE (
    CALCULATE ( COUNTROWS ( Incidents ), Incidents[SLA Met] = 1 ),
    CALCULATE ( COUNTROWS ( Incidents ), NOT ISBLANK ( Incidents[SLA Met] ) )
)

Breached Incidents =
CALCULATE ( COUNTROWS ( Incidents ), Incidents[SLA Met] = 0 )

-- KPI card colour helper: red when below the 90% target
SLA Status Colour =
IF ( [SLA Compliance %] < 0.90, "#C0504D", "#2C9C8F" )
```

## Resolution time (MTTR)

```DAX
MTTR (Hours) =
CALCULATE (
    AVERAGE ( Incidents[Resolution Hours] ),
    NOT ISBLANK ( Incidents[resolved_at] )
)

Median TTR (Hours) =
CALCULATE (
    MEDIAN ( Incidents[Resolution Hours] ),
    NOT ISBLANK ( Incidents[resolved_at] )
)
```

## Quality & experience

```DAX
Reopen Rate % =
DIVIDE (
    CALCULATE ( [Total Incidents], Incidents[reopen_count] > 0 ),
    [Total Incidents]
)

Average CSAT = AVERAGE ( Incidents[csat] )
```

## Time intelligence (for the trend page)

```DAX
Incidents MoM % =
VAR Prev =
    CALCULATE ( [Total Incidents], DATEADD ( 'Calendar'[Date], -1, MONTH ) )
RETURN DIVIDE ( [Total Incidents] - Prev, Prev )
```

---

### Suggested KPI alert (Power BI Service)

On the **SLA Compliance %** card, add a *Data alert*:
trigger when the value drops **below 0.90**, check **daily**. This mirrors the
"set up KPI alerts" responsibility in the job description.
