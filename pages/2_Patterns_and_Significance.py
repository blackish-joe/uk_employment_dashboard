"""Page: Patterns & Significance (RQ3, H0-1/H1-1).

Author: Noel Amadi (Student ID: 12299372673)
Module: LDS7007M L02 Applied Research Project, York St John University
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from scipy import stats
from dashboard_utils import load_data, region_filters, kpi_row, compute_shock_comparison, PALETTE, PLOTLY_LAYOUT, TEAL, CORAL, GOLD, NAVY, GREY

st.set_page_config(page_title="UK Regional Employment | Patterns & Significance", page_icon="\U0001F52C", layout="wide")

df_full = load_data()
df, regions_in_view, y0, y1 = region_filters(df_full, key_prefix="patterns")
panel = df_full[df_full["Year"].between(y0, y1)]

st.title("Patterns, Variation & Significance")
st.caption("RQ3 \u00b7 What patterns and variations emerge across regions? \u2014 H0\u2081/H1\u2081 \u00b7 Is the variation statistically significant?")
kpi_row(df_full, y0, y1)
st.markdown("---")

# ------------------------------------------------------------------
# RQ3: volatility/rank bubble chart + correlation heatmap
# ------------------------------------------------------------------
st.header("RQ3 \u00b7 Patterns & Variation")
col1, col2 = st.columns([2, 3])

with col1:
    st.subheader("Volatility vs. average rank")
    vol = panel.groupby("Region")["Employment_Rate"].std().rename("Volatility")
    ranked = panel.assign(rank=panel.groupby("Year")["Employment_Rate"].rank(ascending=False))
    avg_rank = ranked.groupby("Region")["rank"].mean().rename("AvgRank")
    # SD of rank measures positional MOVEMENT; mean rank measures LEVEL. They are
    # different properties and are reported separately (report Section 5.4).
    rank_sd = ranked.groupby("Region")["rank"].std().rename("RankSD")
    change_pp = panel.pivot_table(index="Region", columns="Year", values="Employment_Rate")
    net_change = (change_pp[y1] - change_pp[y0]) if (y0 in change_pp.columns and y1 in change_pp.columns) else pd.Series(0, index=vol.index)
    bubble = pd.concat([vol, avg_rank, rank_sd, net_change.rename("NetChange")], axis=1).dropna()
    fig_bub = px.scatter(
        bubble, x="AvgRank", y="Volatility", size=bubble["NetChange"].abs().clip(lower=0.3),
        color=bubble.index, text=bubble.index, color_discrete_sequence=PALETTE,
        labels={"AvgRank": "Average rank (1 = highest)", "Volatility": "Volatility (std dev, pp)"},
    )
    fig_bub.update_traces(textposition="top center", showlegend=False)
    fig_bub.update_layout(height=460, **PLOTLY_LAYOUT)
    fig_bub.update_layout(showlegend=False)
    st.plotly_chart(fig_bub, width="stretch")
    st.caption("Bubble size = |net change over the selected range|. Left = consistently high; "
               "low = stable in rate. Positional movement is a separate property, shown below.")
    st.markdown("**Positional movement: SD of yearly rank**")
    st.caption("Mean rank measures a region's typical level; the SD of its yearly rank "
               "measures how much that position actually moves. The two order the regions "
               "differently (report Section 5.4).")
    fig_sd = go.Figure(go.Bar(
        x=rank_sd.sort_values().values, y=rank_sd.sort_values().index, orientation="h",
        marker_color=NAVY, text=[f"{v:.2f}" for v in rank_sd.sort_values().values],
        textposition="outside",
    ))
    fig_sd.update_layout(height=340, xaxis_title="SD of yearly rank", yaxis_title="",
                         showlegend=False, **PLOTLY_LAYOUT)
    st.plotly_chart(fig_sd, width="stretch")

with col2:
    st.subheader("Do regions move together?")
    corr_matrix = panel.pivot(index="Year", columns="Region", values="Employment_Rate").corr()
    fig_corr = px.imshow(corr_matrix, color_continuous_scale="RdBu", zmin=0, zmax=1, aspect="auto",
                          labels=dict(color="Correlation"))
    fig_corr.update_layout(height=460, **PLOTLY_LAYOUT)
    st.plotly_chart(fig_corr, width="stretch")
    if corr_matrix.shape[0] > 1:
        avg_corr = corr_matrix.values[np.triu_indices_from(corr_matrix.values, k=1)].mean()
        st.caption(f"Average pairwise correlation: {avg_corr:.2f} \u2014 regions overwhelmingly move together with the national cycle.")

st.markdown("---")

# ------------------------------------------------------------------
# RQ3: comparative shock analysis, 2008-11 vs 2020-21 (report Section 5.5)
# ------------------------------------------------------------------
st.header("RQ3 \u00b7 Comparative shock analysis: 2008-11 vs 2020-21")
st.caption(
    "Fixed shock windows (2007 peak \u2192 2011 trough; 2019 peak \u2192 the lower of 2020/2021 as "
    "trough), evaluated against 2024, the final year of the panel. These windows do not move "
    "with the year-range slider; only the region selection below applies."
)

shock = compute_shock_comparison(df_full)
shock_view = shock.loc[[r for r in regions_in_view if r in shock.index]]

if len(shock_view) == 0:
    st.info("Select at least one region to view the shock comparison.")
else:
    shock_order = shock_view.sort_values("fall_2008_11", ascending=False).index.tolist()
    shock_view = shock_view.loc[shock_order]

    col5, col6 = st.columns(2)

    with col5:
        st.subheader("Depth of fall from pre-shock peak")
        fig_fall = go.Figure()
        fig_fall.add_trace(go.Bar(
            y=shock_order, x=shock_view["fall_2008_11"], orientation="h", name="2008-11",
            marker_color=CORAL,
        ))
        fig_fall.add_trace(go.Bar(
            y=shock_order, x=shock_view["fall_2020_21"], orientation="h", name="2020-21",
            marker_color=GOLD,
        ))
        fig_fall.update_layout(
            height=420, barmode="group", xaxis_title="Fall in employment rate (pp)",
            yaxis=dict(autorange="reversed"), **PLOTLY_LAYOUT,
        )
        st.plotly_chart(fig_fall, width="stretch")
        st.caption(
            "Depth of fall measures **resistance**: how much employment fell (Martin, 2012). "
            "Report Figure 13."
        )

    with col6:
        st.subheader("Recovery duration: years to return to pre-shock peak")
        pattern08 = ["/" if c else "" for c in shock_view["censored_2008_11"]]
        pattern20 = ["/" if c else "" for c in shock_view["censored_2020_21"]]
        fig_dur = go.Figure()
        fig_dur.add_trace(go.Bar(
            y=shock_order, x=shock_view["duration_2008_11"], orientation="h", name="2008-11",
            marker_color=CORAL, marker_pattern_shape=pattern08,
        ))
        fig_dur.add_trace(go.Bar(
            y=shock_order, x=shock_view["duration_2020_21"], orientation="h", name="2020-21",
            marker_color=GOLD, marker_pattern_shape=pattern20,
        ))
        fig_dur.update_layout(
            height=420, barmode="group", xaxis_title="Years from trough to recovery",
            yaxis=dict(autorange="reversed"), **PLOTLY_LAYOUT,
        )
        st.plotly_chart(fig_dur, width="stretch")
        n_censored_20 = int(shock_view["censored_2020_21"].sum())
        st.caption(
            "Recovery duration measures **recovery**: how long it took (Martin, 2012). Hatched "
            f"bars (\u00d7{n_censored_20} here) had not returned to their pre-shock peak by 2024; "
            "their duration is right-censored at the number of years observed, not estimated. "
            "Report Figure 13B."
        )

    if len(shock_view) < 3:
        st.info(
            f"Only {len(shock_view)} region(s) selected: too few to report a cross-episode "
            "correlation meaningfully. Select at least 3 regions."
        )
    else:
        r_fall, p_fall = stats.pearsonr(shock_view["fall_2008_11"], shock_view["fall_2020_21"])
        r_dur, p_dur = stats.pearsonr(shock_view["duration_2008_11"], shock_view["duration_2020_21"])
        c1, c2 = st.columns(2)
        c1.metric("Depth-of-fall correlation across the two shocks", f"r = {r_fall:.2f}", f"p = {p_fall:.2f}")
        c2.metric("Recovery-duration correlation across the two shocks", f"r = {r_dur:.2f}", f"p = {p_dur:.2f}")
        if len(shock_view) != 12:
            st.warning(
                f"You are viewing a **subset** ({len(shock_view)} regions), not the full panel "
                "of 12 the report's r = -0.16 (depth) and r = 0.48 (duration) were computed over. "
                "Read the correlations above as descriptive of this selection only."
            )
        else:
            st.caption(
                "A region's depth of fall in one shock is not a reliable guide to its depth of "
                "fall in the next (weak, non-significant correlation); recovery duration shows a "
                "weak positive association in the opposite direction \u2014 resistance and recovery "
                "behave as distinct properties here, consistent with Martin and Sunley (2015)."
            )

st.markdown("---")

# ------------------------------------------------------------------
# NEW: Labour market composition for a single selected region
# ------------------------------------------------------------------
st.subheader("Labour market composition, single region")
focus_region = st.selectbox("Choose a region to inspect", options=sorted(df_full["Region"].unique()),
                             index=sorted(df_full["Region"].unique()).index("London") if "London" in df_full["Region"].unique() else 0)
region_panel = df_full[(df_full["Region"] == focus_region) & (df_full["Year"].between(y0, y1))].sort_values("Year")
col3, col4 = st.columns([3, 2])
with col3:
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Scatter(x=region_panel["Year"], y=region_panel["Employment_Rate"], name="Employment rate",
                                   mode="lines", stackgroup=None, line=dict(color=TEAL, width=3)))
    fig_comp.add_trace(go.Scatter(x=region_panel["Year"], y=region_panel["Unemployment_Rate"], name="Unemployment rate",
                                   mode="lines", line=dict(color=CORAL, width=2)))
    fig_comp.add_trace(go.Scatter(x=region_panel["Year"], y=region_panel["Inactivity_Rate"], name="Inactivity rate",
                                   mode="lines", line=dict(color=GREY, width=2)))
    fig_comp.update_layout(height=380, xaxis_title="Year", yaxis_title="Rate (%)",
                            title=f"{focus_region}: Employment, Unemployment & Inactivity, {y0}\u2013{y1}", **PLOTLY_LAYOUT)
    st.plotly_chart(fig_comp, width="stretch")
with col4:
    st.subheader("Employment vs. Unemployment")
    fig_scatter = px.scatter(
        df_full[df_full["Year"].between(y0, y1)], x="Unemployment_Rate", y="Employment_Rate",
        color="Region", color_discrete_sequence=PALETTE, hover_data=["Year"],
        labels={"Unemployment_Rate": "Unemployment Rate (%)", "Employment_Rate": "Employment Rate (%)"},
    )
    fig_scatter.update_layout(height=380, **PLOTLY_LAYOUT)
    fig_scatter.update_layout(showlegend=False)
    st.plotly_chart(fig_scatter, width="stretch")

st.markdown("---")

# ------------------------------------------------------------------
# Hypothesis test
# ------------------------------------------------------------------
st.header("H0\u2081 / H1\u2081 \u00b7 Is regional variation statistically significant?")
st.markdown(
    "**H0\u2081:** No statistically significant variation in employment rates across UK regions, 2004\u20132024.  \n"
    "**H1\u2081:** There is a statistically significant variation in employment rates across UK regions, 2004\u20132024."
)
MIN_PER_GROUP = 5          # minimum observations per region for the test to be shown
FULL_K, FULL_N = 12, 252   # the pre-specified panel H0-1 was framed over

groups = [g["Employment_Rate"].values for _, g in panel.groupby("Region")]
n, k = len(panel), panel["Region"].nunique()
smallest_group = min((len(g) for g in groups), default=0)
is_full_panel = (n == FULL_N and k == FULL_K)

if k < 2:
    st.info("Select at least two regions to run the significance test.")
elif smallest_group < MIN_PER_GROUP:
    st.warning(
        f"Test suppressed. The smallest selected region has {smallest_group} observation(s); "
        f"at least {MIN_PER_GROUP} per region are required for the statistic to be "
        "meaningful. Widen the year range or select more regions."
    )
else:
    h_stat, p_value = stats.kruskal(*groups)
    # epsilon-squared is negative when H < k-1; a negative proportion of variance is not
    # interpretable, so it is clamped at zero (report Section 4.4).
    epsilon_raw = (h_stat - k + 1) / (n - k)
    epsilon_sq = max(epsilon_raw, 0.0)

    if not is_full_panel:
        st.warning(
            f"You are testing a **subset** ({k} regions, {n} observations), not the "
            f"pre-specified panel of {FULL_K} regions and {FULL_N} observations that "
            "H0-1 was framed over. Read the result below as descriptive of this "
            "selection only. Repeatedly changing the selection and reading off "
            "whichever result appears is not a valid test of H0-1, and no correction "
            "for multiple comparison is applied here."
        )

    c1, c2, c3 = st.columns(3)
    c1.metric("H statistic", f"{h_stat:.2f}")
    c2.metric("p-value", f"{p_value:.2e}")
    c3.metric("Effect size (\u03b5\u00b2)", f"{epsilon_sq:.2f}")
    if epsilon_raw < 0:
        st.caption("\u03b5\u00b2 computed as negative (H < k \u2212 1) and clamped to 0: on this "
                   "selection, region is associated with no detectable share of the variation.")

    scope = "the full 2004\u20132024 panel" if is_full_panel else "the current selection"
    if p_value < 0.05:
        verdict = (f"p < 0.05 on {scope}: employment-rate distributions differ significantly "
                   f"between the selected regions, with region associated with approximately "
                   f"{epsilon_sq*100:.0f}% of the variation.")
        if is_full_panel:
            verdict += " On the full panel this is the basis for rejecting H0-1."
        st.success(verdict)
    else:
        st.warning(f"p \u2265 0.05 on {scope}: no significant difference detected. Note that "
                   "this is 'no difference detected on this selection', not evidence of no "
                   "difference.")

    order = panel.groupby("Region")["Employment_Rate"].median().sort_values(ascending=False).index
    fig_box = px.box(panel, x="Region", y="Employment_Rate", category_orders={"Region": list(order)},
                      color="Region", color_discrete_sequence=PALETTE)
    fig_box.update_layout(height=460, showlegend=False, xaxis_title="", yaxis_title="Employment Rate (%)", **PLOTLY_LAYOUT)
    fig_box.update_xaxes(tickangle=60)
    st.plotly_chart(fig_box, width="stretch")

    st.caption(
        "Caveat (report Section 3.6.2): the Kruskal-Wallis test assumes independent observations. "
        "This result is best read as evidence of cross-sectional regional variation, corroborated by an "
        "external source (McCurdy, 2024) and a per-region trend-slope robustness check, not as a complete "
        "time-series model."
    )
st.markdown("---")
with st.expander("View and download the filtered data"):
    st.dataframe(df.sort_values(["Region", "Year"]), width="stretch")
    st.download_button("Download filtered data as CSV", data=df.to_csv(index=False).encode("utf-8"),
                        file_name="employment_filtered.csv", mime="text/csv")

st.caption("Data: ONS Annual Population Survey (Open Government Licence), accessed via NOMIS.")
