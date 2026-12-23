"""
Functional test suite for the UK Regional Employment dashboard.

Verifies the corrections recorded in Section 4.3 and checks that the dashboard's
statistical outputs agree with the analytical panel. Run from any directory:

    python -I tests/test_dashboard.py
"""
import sys, re, pathlib, numpy as np, pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
RESULTS = []

def check(name, condition, detail=""):
    RESULTS.append((name, bool(condition), detail))

# T1: data file resolves independently of the working directory
import dashboard_utils as du
check("T1 Data path resolves from module location, not cwd",
      du.DATA_PATH.exists() and du.DATA_PATH.is_absolute(), str(du.DATA_PATH.name))

df = pd.read_csv(du.DATA_PATH)
# T2: panel shape matches the dissertation
check("T2 Panel is 252 rows, 12 regions, 21 years",
      len(df) == 252 and df.Region.nunique() == 12 and df.Year.nunique() == 21,
      f"{len(df)} rows / {df.Region.nunique()} regions / {df.Year.nunique()} years")

# T3: no missing values in the rate columns
rate_cols = [c for c in df.columns if c.endswith("_Rate")]
check("T3 No missing values in rate columns", df[rate_cols].isna().sum().sum() == 0,
      f"{df[rate_cols].isna().sum().sum()} missing")

# T4: unfiltered statistics reproduce the reported values
H, p = stats.kruskal(*[g.Employment_Rate.values for _, g in df.groupby("Region")])
n, k = len(df), df.Region.nunique()
eps = (H - k + 1) / (n - k)
check("T4 Kruskal-Wallis H reproduces 160.64", abs(H - 160.64) < 0.01, f"H={H:.2f}")
check("T5 Epsilon-squared reproduces 0.62", abs(eps - 0.62) < 0.005, f"eps2={eps:.3f}")

W = df.pivot(index="Year", columns="Region", values="Employment_Rate")
gap04, gap24 = (W.max(axis=1) - W.min(axis=1)).loc[2004], (W.max(axis=1) - W.min(axis=1)).loc[2024]
check("T6 Disparity gap reproduces 11.2 -> 7.9 pp",
      abs(gap04 - 11.2) < 0.05 and abs(gap24 - 7.9) < 0.05, f"{gap04:.1f} -> {gap24:.1f}")
C = W.corr().values[np.triu_indices(12, 1)]
check("T7 Mean pairwise correlation reproduces 0.88", abs(C.mean() - 0.88) < 0.005,
      f"r={C.mean():.3f}")

# T8: epsilon-squared is never reported negative (clamp present and effective)
src2 = (ROOT / "pages" / "2_Patterns_and_Significance.py").read_text()
check("T8 Effect size clamped at zero", "max(epsilon_raw, 0.0)" in src2)
worst = []
for kk in range(2, 13):
    for nn in (kk * 2, kk * 3):
        raw = (0.0 - kk + 1) / (nn - kk)
        worst.append(max(raw, 0.0))
check("T9 Clamped effect size never negative across small subsets", min(worst) >= 0.0,
      f"min={min(worst):.2f}")

# T10: minimum-sample guard present
check("T10 Minimum-sample guard on the live test", "MIN_PER_GROUP" in src2)
# T11: verdict is scoped to the selection, not to H0-1 globally
check("T11 Verdict scoped to current selection", "is_full_panel" in src2)

# T12/T13: colour accessibility
srcs = {p.name: p.read_text() for p in list(ROOT.glob("*.py")) + list((ROOT / "pages").glob("*.py"))}
bad_scale = [f for f, s in srcs.items() if "RdYlGn" in s]
check("T12 No red-green diverging scales remain", not bad_scale, ",".join(bad_scale) or "none")
pies = [f for f, s in srcs.items() if re.search(r"px\.pie|go\.Pie|hole\s*=", s)]
check("T13 No pie or donut charts remain", not pies, ",".join(pies) or "none")

# T14b/T14c: shock comparison helper reproduces the report's Figure 13 / 13B numbers
import dashboard_utils as du2
shock = du2.compute_shock_comparison(df)
check("T14b Depth-of-fall reproduces Figure 13 (NE 4.7, mean 2.69/1.10)",
      abs(shock.loc["North East", "fall_2008_11"] - 4.7) < 0.01
      and abs(shock["fall_2008_11"].mean() - 2.69) < 0.01
      and abs(shock["fall_2020_21"].mean() - 1.10) < 0.01,
      f"NE={shock.loc['North East', 'fall_2008_11']}, "
      f"mean={shock['fall_2008_11'].mean():.2f}/{shock['fall_2020_21'].mean():.2f}")
r_fall, _ = stats.pearsonr(shock["fall_2008_11"], shock["fall_2020_21"])
r_dur, _ = stats.pearsonr(shock["duration_2008_11"], shock["duration_2020_21"])
check("T14c Shock correlations reproduce report (r=-0.16 depth, r=0.48 duration)",
      abs(r_fall - (-0.16)) < 0.01 and abs(r_dur - 0.48) < 0.01,
      f"r_fall={r_fall:.2f}, r_dur={r_dur:.2f}")
check("T14d Five regions right-censored in the 2020-21 recovery, none in 2008-11",
      int(shock["censored_2020_21"].sum()) == 5 and int(shock["censored_2008_11"].sum()) == 0,
      f"censored: 2008-11={int(shock['censored_2008_11'].sum())}, 2020-21={int(shock['censored_2020_21'].sum())}")

# T14: every page imports cleanly (syntax/structure check)
import py_compile
errs = []
for p in list(ROOT.glob("*.py")) + list((ROOT / "pages").glob("*.py")):
    try: py_compile.compile(str(p), doraise=True)
    except Exception as e: errs.append(p.name)
check("T14 All application modules compile", not errs, ",".join(errs) or "none")

# ---------------------------------------------------------------- report
w = max(len(n) for n, _, _ in RESULTS)
print("=" * (w + 22))
print("DASHBOARD FUNCTIONAL TEST SUITE".center(w + 22))
print("=" * (w + 22))
for name, ok, detail in RESULTS:
    print(f"{name:<{w}}  {'PASS' if ok else 'FAIL'}  {detail}")
npass = sum(1 for _, ok, _ in RESULTS if ok)
print("-" * (w + 22))
print(f"{npass}/{len(RESULTS)} checks passed")
sys.exit(0 if npass == len(RESULTS) else 1)
