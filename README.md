# Atmos: Weather Intelligence Dashboard (Power BI)

A weather dashboard for **Ondo State's 18 LGAs**, with **Lagos and Abuja as benchmarks**. Its layout takes inspiration from Apple Weather. It shows the forecast and recent conditions, and turns them into planning guidance for farm work. Every guidance rule is tied to a cited source.

**Full case study:** https://claude.ai/artifact/YSDc6N26Dnn91dQDYq3j1Q

## Pages (each in a dark and a light theme)

| Page | What it answers |
|---|---|
| Today | Current conditions and today's outlook for the chosen LGA |
| Hourly | Hour-by-hour metrics, with a metric switcher |
| 10-Day | Daily outlook for the next 10 days |
| Map | How conditions vary across the LGAs |
| Compare | One LGA against the Lagos and Abuja benchmarks |
| Unusual | How the forecast departs from the recent record |
| Planning | Cowpea spray windows, field-work suitability, heat-stress hours, maize flowering heat (switch). Hovering explains each recommendation. |
| Evidence | The 8 rules behind Planning: test, status, source and limitation |

## Data
- Source: Open-Meteo forecast and archive (CC BY 4.0).
- Model: Fact_Hourly 101,920 rows, Fact_Daily 7,620, Fact_PlanBlock 1,600.
- Build snapshot: forecast issued 3 Dec 2026 14:45 WAT, valid 3–12 Dec; archive to 27 Nov 2026.

## Method notes
- Each Planning rule carries a status: **Published, adapted**, **Provisional** or **Atmos heuristic**. Each also links its source and states its limitation (see the Evidence page).
- The guidance describes conditions, not instructions. The product label always takes precedence.

## Build
Power BI Desktop (DAX, Power Query) with Deneb (Vega-Lite) custom visuals. The visual specs are generated in Python.

## Screenshots
See `01_today_dark.jpg` … `16_evidence.jpg` in this folder.
