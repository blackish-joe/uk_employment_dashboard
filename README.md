# UK Regional Employment Dashboard, 2004–2024

A three-page, Power BI-style Streamlit report built on real ONS/NOMIS Annual Population
Survey data, per Chapter 3, Section 3.7 of the accompanying research proposal.

## Folder structure (must be kept exactly like this — Streamlit's multi-page routing
## depends on the `pages/` folder sitting next to `app.py`)

```
dashboard/
├── app.py                                    ← entry point / Overview page
├── dashboard_utils.py                        ← shared data loading, filters, KPI cards
├── employment_analysis_ready.csv             ← cleaned dataset the app reads
├── employment_uk_regions_2004_2024_tidy.csv  ← original raw tidy dataset (reference only)
├── requirements.txt
├── .streamlit/
│   └── config.toml                           ← dark theme (matches the brand colours used in charts)
└── pages/
    ├── 1_Trends_and_Disparity.py
    └── 2_Patterns_and_Significance.py
```

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit auto-detects the `pages/` folder and adds a page selector to the sidebar —
you don't run each page separately.

## The three pages

**Overview** (`app.py`)
- 5 KPI cards: latest UK average, change over range, current regional gap, most-improved
  region, most-volatile region
- Full regional trend chart with UK average overlay
- Leaderboard bar chart (ranked, latest year) + a region-band bar chart (Above 75% / 70–75% /
  Below 70%)
- **Small multiples grid** — all 12 regions on one shared axis scale, for an at-a-glance
  shape comparison (a genuine Power BI-style addition beyond the original 5 figures)

**Trends & Disparity** (`pages/1_...py`) — RQ1 and RQ2
- Trend chart + a **slope chart** (2004 vs. 2024 per region, colour-coded up/down)
- Ranked change-by-region bar chart
- Disparity gap over time
- **Region × Year heatmap matrix** — a new chart type, showing every region-year cell
  colour-coded by employment rate, useful for spotting the 2008 and COVID dips at a glance
- Top/bottom-region leaderboard tables

**Patterns & Significance** (`pages/2_...py`) — RQ3 and H0₁/H1₁
- **Volatility-vs-rank bubble chart** (bubble size = net change) — new
- Region correlation heatmap
- **Labour market composition chart** — Employment/Unemployment/Inactivity rate together
  for any one selected region (uses data columns the original dashboard didn't visualise)
- **Employment vs. Unemployment scatter**, coloured by region — new
- The live Kruskal-Wallis significance test (recalculates on your filtered selection),
  with the independence-assumption caveat always shown
- Data table + CSV download

All three pages share the same sidebar filters (region, year range, static-comparison
toggle) and the same KPI row, so the report feels like one connected Power BI-style
workbook rather than three disconnected charts.

## Deploying (e.g. to publish alongside the GitHub write-up)

1. Push this whole folder (including `pages/` and `.streamlit/`) to a GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io), deploy a new app pointing at
   your repo and `app.py`. The `pages/` folder and theme are picked up automatically.

## Status note

This is the completed **Objective 4** deliverable (interactive tool). The **Phase 2
evaluation** — comparing this against a static equivalent for user comprehension
(RQ4/H0₂/H1₂) — has not yet been run; see the project completion plan in the thesis,
Chapter 3, Section 3.13. For that evaluation's static condition, export a fixed PDF/image
snapshot of one filtered view rather than relying on the in-app "Static comparison mode"
toggle, so participants in that condition have no access to the underlying interactivity.
