"""Page: Trends & Disparity (RQ1, RQ2).

Author: Noel Amadi (Student ID: 12299372673)
Module: LDS7007M L02 Applied Research Project, York St John University
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from dashboard_utils import load_data, region_filters, kpi_row, PALETTE, PLOTLY_LAYOUT, TEAL, CORAL, GOLD, NAVY

st.set_page_config(page_title="UK Regional Employment | Trends & Disparity", page_icon="\U0001F4C8", layout="wide")

df_full = load_data()
df, regions_in_view, y0, y1 = region_filters(df_full, key_prefix="trends")

st.title("Trends & Disparity")
st.caption("RQ1 \u00b7 How have employment rates changed across regions? \u2014 RQ2 \u00b7 What regional disparities exist, and how have they evolved?")
kpi_row(df_full, y0, y1)
st.markdown("---")

# ------------------------------------------------------------------
# RQ1: trend chart + slope chart, side by side
# ------------------------------------------------------------------
st.header("RQ1 \u00b7 Regional Trends")
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("Employment rate over time")
    fig = go.Figure()
    for i, region in enumerate(sorted(df["Region"].unique())):
        sub = df[df["Region"] == region].sort_values("Year")
        fig.add_trace(go.Scatter(x=sub["Year"], y=sub["Employment_Rate"], mode="lines+markers",
                                  name=region, line=dict(width=2, color=PALETTE[i % len(PALETTE)]),
                                  marker=dict(size=3)))
    uk_line = df_full[df_full["Year"].between(y0, y1)].groupby("Year")["Employment_Rate"].mean().reset_index()
    fig.add_trace(go.Scatter(x=uk_line["Year"], y=uk_line["Employment_Rate"], mode="lines",
                              name="UK average", line=dict(width=4, color="black", dash="dash")))
    fig.update_layout(height=460, xaxis_title="Year", yaxis_title="Employment Rate (%)", **PLOTLY_LAYOUT)
    st.plotly_chart(fig, width="stretch")

with col2:
    st.subheader(f"{y0} vs. {y1}, by region")
    piv = df.pivot_table(index="Region", columns="Year", values="Employment_Rate")
    if y0 in piv.columns and y1 in piv.columns:
        slope_df = piv[[y0, y1]].dropna().sort_values(y1)
        fig_slope = go.Figure()
        for region, row in slope_df.iterrows():
            color = TEAL if row[y1] >= row[y0] else CORAL
            fig_slope.add_trace(go.Scatter(x=[y0, y1], y=[row[y0], row[y1]], mode="lines+markers",
                                            line=dict(color=color, width=2), marker=dict(size=6),
                                            showlegend=False, hovertemplate=f"{region}<br>%{{x}}: %{{y:.1f}}%<extra></extra>"))
        fig_slope.update_layout(height=460, xaxis=dict(tickmode="array", tickvals=[y0, y1]),
                                 yaxis_title="Employment Rate (%)", **PLOTLY_LAYOUT)
        fig_slope.update_layout(showlegend=False)
        st.plotly_chart(fig_slope, width="stretch")
    else:
        st.info("Select a year range including both endpoints to see the slope chart.")

with st.expander("Change by region, start vs. end of selected range (ranked)"):
    if y0 in piv.columns and y1 in piv.columns:
        change = (piv[y1] - piv[y0]).sort_values()
        fig2 = px.bar(change, orientation="h", labels={"value": f"Change {y0}\u2013{y1} (pp)", "Region": ""},
                      color=change.values, color_continuous_scale=[CORAL, GOLD, TEAL])
        fig2.update_layout(height=400, showlegend=False, coloraxis_showscale=False, **PLOTLY_LAYOUT)
        st.plotly_chart(fig2, width="stretch")

st.markdown("---")

# ------------------------------------------------------------------
# RQ2: disparity gap + heatmap matrix + top/bottom tables
# ------------------------------------------------------------------
st.header("RQ2 \u00b7 Regional Disparity")
col3, col4 = st.columns([2, 3])

with col3:
    st.subheader("Disparity gap over time")
    panel = df_full[df_full["Year"].between(y0, y1)]
    gap = panel.groupby("Year")["Employment_Rate"].agg(["max", "min"]).reset_index()
    gap["Gap"] = gap["max"] - gap["min"]
    fig3 = go.Figure(go.Scatter(x=gap["Year"], y=gap["Gap"], mode="lines+markers", fill="tozeroy",
                                 line=dict(color=CORAL, width=3), fillcolor="rgba(228,87,46,0.15)"))
    fig3.update_layout(height=380, xaxis_title="Year", yaxis_title="Gap (pp)", **PLOTLY_LAYOUT)
    st.plotly_chart(fig3, width="stretch")
    if len(gap) > 2:
        corr = gap["Year"].corr(gap["Gap"])
        st.caption(f"Correlation of gap with year: r = {corr:.2f}. Gap {gap['Year'].min()}: "
                   f"{gap['Gap'].iloc[0]:.1f}pp \u2192 {gap['Year'].max()}: {gap['Gap'].iloc[-1]:.1f}pp.")

with col4:
    st.subheader("Region \u00d7 Year matrix (employment rate)")
    matrix = panel.pivot(index="Region", columns="Year", values="Employment_Rate")
    matrix = matrix.loc[matrix.mean(axis=1).sort_values(ascending=False).index]
    fig4 = px.imshow(matrix, color_continuous_scale="RdBu", aspect="auto",
                      labels=dict(color="Rate (%)"))
    fig4.update_layout(height=380, **PLOTLY_LAYOUT)
    st.plotly_chart(fig4, width="stretch")

c5, c6 = st.columns(2)
with c5:
    st.markdown("**Highest-employment region, by year (count)**")
    top = panel.loc[panel.groupby("Year")["Employment_Rate"].idxmax(), ["Year", "Region"]]
    st.dataframe(top["Region"].value_counts().rename("Years at top"), width="stretch")
with c6:
    st.markdown("**Lowest-employment region, by year (count)**")
    bot = panel.loc[panel.groupby("Year")["Employment_Rate"].idxmin(), ["Year", "Region"]]
    st.dataframe(bot["Region"].value_counts().rename("Years at bottom"), width="stretch")

st.caption(
    "Data: ONS Annual Population Survey (Open Government Licence), accessed via NOMIS. "
    "Methodology: research proposal, Chapter 3."
)
