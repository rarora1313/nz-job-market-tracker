# NZ Job Market Tracker

**Live dashboard → https://rarora1313.github.io/nz-job-market-tracker/**

Where is hiring happening in New Zealand — and what happened to tech? This project turns MBIE's
**Jobs Online** series (online job advertisements from Seek and Trade Me, May 2007 – today) into an
interactive tracker by region, industry and occupation. I built it while job hunting in this market:
the fastest way to understand a job market is to chart it.

![Dashboard screenshot](docs/screenshot.png)

## Key findings (data to June 2026)

1. **The recovery is real — and broad.** Total online job ads are up **+13.4% year-on-year**, the
   strongest annual growth since the 2021 rebound. Every region is up, led by **Canterbury (+27.1%)**.

2. **Tech had the hardest boom-and-bust in the country.** IT job ads peaked in **July 2021**, then
   fell roughly **80% to their trough** — the deepest fall of any industry group — and still sit
   **66% below peak**. But they've turned: **+13% over the past year**.

3. **The occupation mix tells you where the economy is.** The fastest-growing ads in the year to
   June 2026 are service and infrastructure roles — checkout operators (+181%), bus and coach
   drivers (+100%), contact-centre workers (+70%) — while trades linked to consumer discretionary
   spend (hairdressers, beauty therapists, sheetmetal and electronics trades) are still shrinking.

4. **Professional roles are recovering more slowly than the market** (+10.7% vs +13.4% overall) —
   consistent with white-collar hiring lagging the cycle.

## Data

Single source: [MBIE Jobs Online](https://www.mbie.govt.nz/business-and-employment/employment-and-skills/labour-market-reports-data-and-analysis/jobs-online)
(CC BY 4.0) — a monthly index (May 2007 = 100) of online job advertisements, unadjusted series:

- by **region** (Auckland, Wellington, Canterbury, North/South Island Other)
- by **industry** (10 groups, including IT)
- by **occupation group** (8 ANZSCO major groups) and **skill level**
- plus quarterly annual-change figures for ~350 detailed ANZSCO occupations

**Caveats:** the index counts *ads, not jobs* — employer advertising behaviour moves it without any
change in hiring. Series are not seasonally adjusted, so year-on-year comparisons are safer than
month-to-month. Index levels are relative to each series' own May 2007 base, so levels aren't
comparable across series — trends are.

## Repository layout

```
data/raw/            Source files as downloaded from MBIE
data/processed/      Tidy monthly series
src/prepare_data.py  Cleans the data, computes KPIs, writes docs/data.js
docs/                GitHub Pages dashboard (index.html + data.js), dependency-free SVG
```

## Reproduce it

```bash
pip install -r requirements.txt
python src/prepare_data.py
# open docs/index.html in a browser
```

## Design notes

Hand-built SVG charts (no libraries): crosshair tooltips, a colour-blind-validated palette,
automatic dark mode, a table view for every chart, and an *emphasis* chart for the tech story —
IT in colour, the other nine industries deliberately greyed, because the story is one series.

Companion project: [NZ Rental Affordability Tracker](https://github.com/rarora1313/nz-rental-affordability).
