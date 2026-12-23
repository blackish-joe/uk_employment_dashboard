# Dashboard corrections applied

Author: Noel Amadi (Student ID: 12299372673)
Module: LDS7007M L02 Applied Research Project, York St John University

These changes implement the six issues identified in Section 4.4 of the report.

| # | Issue | Change | File |
|---|-------|--------|------|
| 1 | "Static comparison mode" was not a valid control condition — it locks the two sidebar filters only, while tooltips, zoom, legend selection, the region selector, expanders, the CSV download and page navigation all remain interactive | Toggle retained as a demonstration aid; help text and on-screen notice rewritten to say explicitly that it is **not** the Phase 2 static condition. The evaluation must use a separately produced static PDF, exported in a palette matched to the dashboard | `dashboard_utils.py` |
| 2 | The live Kruskal-Wallis test recomputed on any filter selection and printed a categorical verdict that "H0-1 is rejected", inviting selection until a preferred result appeared | Added `MIN_PER_GROUP = 5` suppression guard; added an explicit warning whenever the selection differs from the pre-specified 12-region / 252-observation panel; verdict text now refers to "the current selection" and only invokes H0-1 on the full panel | `pages/2_Patterns_and_Significance.py` |
| 3 | Epsilon-squared `(H - k + 1) / (n - k)` can return a negative value on small subsets, displayed as though it were a proportion of variance | Clamped at zero, with a caption explaining when and why the clamp applied | `pages/2_Patterns_and_Significance.py` |
| 4 | The overview donut chart contradicted the design principles claimed in the report, which cite Few (2006) against pie and donut charts | Replaced with a horizontal bar chart (length on a common baseline), with a caption stating the encoding rationale | `app.py` |
| 5 | Both heat maps used a red-to-green (`RdYlGn`) scale, which is not colour-blind safe | Changed to red-to-blue (`RdBu`), preserving the diverging structure | both `pages/*.py` |
| 6 | `load_data()` read its CSV by relative path, so the app failed if launched from another directory; and `app.py` carried a pen name in its header rather than the author's own | Path now resolved via `Path(__file__).resolve().parent`; author name and student ID applied to every file | `dashboard_utils.py`, all files |

## Additional improvement

The "volatility vs average rank" bubble chart implied that mean rank measures positional
stability. It does not — mean rank measures *level*. A separate bar chart of the **standard
deviation of yearly rank** has been added beneath it, which is the measure that actually
answers the stability part of RQ3 (report Section 5.4).

## Additional feature: comparative shock analysis (2008-11 vs 2020-21)

Report Sections 3.4.4, 3.4.6 and 5.5 compare the two shocks on two measures — depth of fall
(resistance) and recovery duration (resistance vs recovery, Martin, 2012) — that were not
previously represented anywhere in the dashboard.

| Addition | Detail | File |
|---|---|---|
| `compute_shock_comparison()` | Computes depth of fall and recovery duration for all twelve regions over the fixed shock windows (2007→2011; 2019→lower of 2020/2021, evaluated against 2024). Mirrors `shock_comparison.py` in the analysis code exactly — both were checked against the same verified numbers | `dashboard_utils.py` |
| New RQ3 section: "Comparative shock analysis" | Two linked bar charts (depth of fall; recovery duration, with hatched bars for regions not yet recovered by 2024), plus the two cross-episode correlations, filtered by the region selector. The fixed shock windows do not move with the year-range slider — this is stated on screen, the same way the static-mode and subset caveats are stated elsewhere on this page | `pages/2_Patterns_and_Significance.py` |

Verified to reproduce the report exactly: North East 4.7pp (deepest 2008-11 fall), mean falls
2.69pp/1.10pp, depth-of-fall correlation r = -0.16, recovery-duration correlation r = 0.48, and
five regions right-censored (not recovered by 2024) in 2020-21 against none in 2008-11 — see
`tests/test_dashboard.py`, T14b–T14d.

## Run

```
cd uk_employment_dashboard
pip install -r requirements.txt
streamlit run app.py
```
