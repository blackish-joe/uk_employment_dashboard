"""
UK Regional Employment Dashboard, 2004-2024 -- Overview
Author: Noel Amadi (Student ID: 12299372673)
Module: LDS7007M L02 Applied Research Project, York St John University

Run:      streamlit run app.py
Deploy:   push this folder (with pages/) to GitHub, deploy via Streamlit Community Cloud.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from dashboard_utils import load_data, region_filters, kpi_row, PALETTE, PLOTLY_LAYOUT, TEAL, CORAL, GOLD, NAVY

st.set_page_config(page_title="UK Regional Employment | Overview", page_icon="\U0001F4CA", layout="wide")

df_full = load_data()
df, regions_in_view, y0, y1 = region_filters(df_full, key_prefix="overview")

st.title("UK Regional Employment, 2004\u20132024")
st.caption(
    "Overview \u00b7 A data-driven analysis of employment-rate disparity across the 12 UK regions and "
    "nations. Built with Python, Pandas, Plotly and Streamlit. Use the pages in the sidebar for the "
    "detailed RQ-by-RQ breakdown."
)

kpi_row(df_full, y0, y1)
st.markdown("---")

# ------------------------------------------------------------------
# ROW 1: Big trend chart (full width)
# ------------------------------------------------------------------
st.subheader("Employment rate by region, over time")
fig = go.Figure()
for i, region in enumerate(sorted(df["Region"].unique())):
    sub = df[df["Region"] == region].sort_values("Year")
    fig.add_trace(go.Scatter(
        x=sub["Year"], y=sub["Employment_Rate"], mode="lines", name=region,
        line=dict(width=2, color=PALETTE[i % len(PALETTE)]),
        hovertemplate="%{fullData.name}<br>%{x}: %{y:.1f}%<extra></extra>",
    ))
uk_line = df_full[df_full["Year"].between(y0, y1)].groupby("Year")["Employment_Rate"].mean().reset_index()
fig.add_trace(go.Scatter(x=uk_line["Year"], y=uk_line["Employment_Rate"], mode="lines",
                          name="UK average", line=dict(width=4, color="black", dash="dash")))
fig.update_layout(height=430, xaxis_title="Year", yaxis_title="Employment Rate (%)", **PLOTLY_LAYOUT)
st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------
# ROW 2: Leaderboard (ranked bar) + region-band bar chart, side by side
# ------------------------------------------------------------------
col1, col2 = st.columns([3, 2])
with col1:
    st.subheader(f"Leaderboard: employment rate, {y1}")
    latest = df_full[df_full["Year"] == y1].set_index("Region")["Employment_Rate"].sort_values()
    colors = [CORAL if v < latest.median() else TEAL for v in latest.values]
    fig_lb = go.Figure(go.Bar(x=latest.values, y=latest.index, orientation="h", marker_color=colors,
                               text=[f"{v:.1f}%" for v in latest.values], textposition="outside"))
    fig_lb.update_layout(height=420, xaxis_title="Employment Rate (%)", yaxis_title="", **PLOTLY_LAYOUT)
    fig_lb.update_layout(showlegend=False)
    st.plotly_chart(fig_lb, width="stretch")

with col2:
    st.subheader(f"Regions by band, {y1}")
    st.caption("Counts are encoded as bar length rather than as angle: position on a common "
               "baseline is decoded more accurately than area (Few, 2006).")
    bands = pd.cut(latest, bins=[0, 70, 75, 100], labels=["Below 70%", "70\u201375%", "Above 75%"])
    band_counts = bands.value_counts().reindex(["Above 75%", "70\u201375%", "Below 70%"])
    fig_band = go.Figure(go.Bar(
        x=band_counts.values, y=band_counts.index, orientation="h",
        marker_color=[TEAL, GOLD, CORAL],
        text=[f"{v} regions" for v in band_counts.values], textposition="outside",
    ))
    fig_band.update_layout(height=420, xaxis_title="Number of regions", yaxis_title="",
                           showlegend=False,
                           xaxis=dict(range=[0, max(band_counts.values) * 1.35]),
                           **PLOTLY_LAYOUT)
    st.plotly_chart(fig_band, width="stretch")

# ------------------------------------------------------------------
# ROW 3: Small multiples grid -- one mini chart per region
# ------------------------------------------------------------------
st.subheader("Small multiples: every region at a glance")
st.caption("Each panel uses the same y-axis scale (64\u201380%), so shape and level are directly comparable.")
fig_small = px.line(
    df_full[df_full["Year"].between(y0, y1)].sort_values(["Region", "Year"]),
    x="Year", y="Employment_Rate", facet_col="Region", facet_col_wrap=4,
    facet_row_spacing=0.12, facet_col_spacing=0.03, height=500,
    color_discrete_sequence=[NAVY],
)
fig_small.update_yaxes(range=[64, 80], title="")
fig_small.update_xaxes(title="")
fig_small.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1], font=dict(size=11)))
fig_small.update_layout(margin=dict(t=30, b=10, l=10, r=10), showlegend=False)
st.plotly_chart(fig_small, width="stretch")

st.caption(
    "Data: ONS Annual Population Survey (Open Government Licence), accessed via NOMIS. "
    "See **Trends & Disparity** and **Patterns & Significance** in the sidebar for the full RQ-by-RQ analysis."
)
