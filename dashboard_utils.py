"""Shared helpers imported by app.py and every page in pages/.

Author: Noel Amadi (Student ID: 12299372673)
Module: LDS7007M L02 Applied Research Project, York St John University
"""
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

NAVY = "#0B2545"
TEAL = "#1B998B"
CORAL = "#E4572E"
GOLD = "#F4B942"
GREY = "#8D99AE"
PALETTE = px.colors.qualitative.Bold + px.colors.qualitative.Set3

PLOTLY_LAYOUT = dict(
    margin=dict(t=40, b=30, l=10, r=10),
    font=dict(family="Segoe UI, Helvetica, Arial, sans-serif", size=12),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
)


DATA_PATH = Path(__file__).resolve().parent / "employment_analysis_ready.csv"


@st.cache_data
def load_data():
    """Load the analysis-ready panel exported by the notebook.

    The path is resolved relative to this module rather than to the working
    directory, so the app runs from any launch location.
    """
    df = pd.read_csv(DATA_PATH)
    df = df.sort_values(["Region", "Year"]).reset_index(drop=True)
    return df


def region_filters(df, key_prefix=""):
    """Standard sidebar filters, reused identically on every page."""
    all_regions = sorted(df["Region"].unique())
    year_min, year_max = int(df["Year"].min()), int(df["Year"].max())

    st.sidebar.title("Filters")
    st.sidebar.caption("Filters apply across every chart on this page.")
    selected_regions = st.sidebar.multiselect(
        "Region", options=all_regions, default=all_regions, key=f"{key_prefix}_regions"
    )
    year_range = st.sidebar.slider(
        "Year range", min_value=year_min, max_value=year_max,
        value=(year_min, year_max), key=f"{key_prefix}_years"
    )
    static_mode = st.sidebar.toggle(
        "Static comparison mode", value=False, key=f"{key_prefix}_static",
        help="Demonstration aid: locks the region and year filters only. This is NOT the "
             "static condition used in the Phase 2 evaluation \u2014 tooltips, zoom, legend "
             "selection and page navigation remain interactive. The evaluation uses a "
             "separately produced static PDF (report Section 4.4).",
    )
    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Source: ONS Annual Population Survey, via NOMIS. Age 16\u201364, All persons. "
        "See the research proposal, Chapter 3, for full methodology."
    )

    if static_mode:
        regions_in_view, (y0, y1) = all_regions, (year_min, year_max)
        st.sidebar.info("Filters locked. Note: this is a demonstration aid, not the Phase 2 "
                        "static condition.")
    else:
        regions_in_view = selected_regions if selected_regions else all_regions
        y0, y1 = year_range

    mask = df["Region"].isin(regions_in_view) & df["Year"].between(y0, y1)
    return df.loc[mask].copy(), regions_in_view, y0, y1


def compute_shock_comparison(df_full):
    """Depth of fall and recovery duration for the 2008-11 and 2020-21 shocks,
    for every region in df_full (report Sections 3.4.4/3.4.6/5.5).

    Computed over the full, unfiltered panel: the shock windows (2007, 2011,
    2019, 2020/21, 2024) are fixed by the method, not by whatever year range
    is currently selected in the sidebar, so the year-range slider does not
    apply here. The caller is expected to filter the RETURNED table down to
    the regions currently selected, rather than filtering df_full first.
    """
    piv = df_full.pivot(index="Year", columns="Region", values="Employment_Rate")

    fall08 = (piv.loc[2007] - piv.loc[2011]).round(2)
    fall20 = (piv.loc[2019] - piv.loc[2020:2021].min()).round(2)

    def _recovery(peak_year, trough_year_or_window, end_year=2024):
        out = {}
        for region in piv.columns:
            peak = piv.loc[peak_year, region]
            if isinstance(trough_year_or_window, tuple):
                w = piv.loc[trough_year_or_window[0]:trough_year_or_window[1], region]
                trough_year = int(w.idxmin())
            else:
                trough_year = trough_year_or_window
            post = piv.loc[trough_year + 1:end_year, region]
            recovered = post[post >= peak]
            if len(recovered):
                rec_year, duration, censored = int(recovered.index[0]), None, False
                duration = rec_year - trough_year
            else:
                rec_year, duration, censored = None, end_year - trough_year, True
            out[region] = dict(recovered_year=rec_year, duration=duration, censored=censored)
        return pd.DataFrame(out).T

    rec08 = _recovery(2007, 2011)
    rec20 = _recovery(2019, (2020, 2021))

    return pd.DataFrame({
        "fall_2008_11": fall08,
        "fall_2020_21": fall20,
        "duration_2008_11": rec08["duration"].astype(int),
        "censored_2008_11": rec08["censored"].astype(bool),
        "duration_2020_21": rec20["duration"].astype(int),
        "censored_2020_21": rec20["censored"].astype(bool),
    })


def kpi_row(df_full, y0, y1):
    """The five headline KPI cards, reused at the top of every page."""
    panel = df_full[df_full["Year"].between(y0, y1)]
    uk_avg = panel.groupby("Year")["Employment_Rate"].mean()
    change = panel.pivot_table(index="Region", columns="Year", values="Employment_Rate")
    movers = (change[y1] - change[y0]).sort_values(ascending=False) if (y0 in change.columns and y1 in change.columns) else None

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric(f"UK avg. rate ({y1})", f"{uk_avg.get(y1, float('nan')):.1f}%")
    with c2:
        delta = uk_avg.get(y1, np.nan) - uk_avg.get(y0, np.nan)
        st.metric(f"Change {y0}\u2013{y1}", f"{delta:+.1f}pp")
    with c3:
        latest = panel[panel["Year"] == y1]["Employment_Rate"]
        gap = latest.max() - latest.min() if len(latest) else np.nan
        st.metric(f"Regional gap ({y1})", f"{gap:.1f}pp")
    with c4:
        st.metric("Most improved", movers.index[0] if movers is not None else "n/a",
                   f"{movers.iloc[0]:+.1f}pp" if movers is not None else None)
    with c5:
        vol = panel.groupby("Region")["Employment_Rate"].std().sort_values(ascending=False)
        st.metric("Most volatile", vol.index[0] if len(vol) else "n/a",
                   f"\u00b1{vol.iloc[0]:.1f}pp" if len(vol) else None, delta_color="off")
