# Atmos: Weather Intelligence Dashboard (Power BI)

A weather dashboard for **Ondo State's 18 LGAs**, with **Lagos and Abuja as benchmarks**. Its layout takes inspiration from Apple Weather. It shows the forecast and recent conditions, and turns them into planning guidance for farm work. Every guidance rule is tied to a cited source.

Every morning in Ondo State someone needs to know whether they can work on the farm today. Atmos turns free Open-Meteo data into that answer: today's conditions, the next 10 days, comparisons with 1991-2020 normals, and planning rules for spray windows, field-work days and heat stress.

![Today page](images/01_today_dark.jpg)

![Planning page](images/13_planning_dark.jpg)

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

## Planning rules
- **Cowpea spray window:** estimated wind at 2 m of 6 km/h or less, 0 mm rain, and rain chance of 30% or less in that block and the next (06-09, 09-12 or 15-18). Adapted from IITA's cowpea production guide.
- **Field-work day:** under 5 mm of rain that day and under 10 mm the day before (Provisional).
- **Heat stress:** hours in each NOAA Heat Index category.
- **Maize flowering heat:** daytime high of 37.9 °C or more. Off by default.
- **Unusual day:** a high or low more than 2 standard deviations from the 1991-2020 normal, or rain above the 95th percentile.

## Limitations
- Values are model grid-cell averages, not weather-station readings.
- Wind at 2 m is estimated from 10 m wind, and gusts are ignored in the spray test.
- The Heat Index assumes shade and light wind; it is not an occupational exposure limit.
- This is not agronomic advice. Follow the product label.

## What is in this repository
| Path | Contents |
|---|---|
| `images/` | Screenshots of the pages in dark and light themes |
| `queries/` | Power Query (M) code, one file per query |
| `dax/` | DAX measures |
| `scripts/` | Python that generates the Compare, Unusual, Planning and tooltip visuals |
| `powerbi/` | Report theme and icon licence |

The `.pbix` file is not included. To use the normals query, point `pNormalsLocalPath` at your own copy of the normals CSV.

Boundaries: geoBoundaries, sourced from GRID3 (CC BY 4.0). Icons: Meteocons by Bas Milius (MIT).
