"""Home Dashboard page for BioGrowth Lab."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.ui_theme import render_animated_hero, render_data_source_banner
from utils.visualizations import get_plotly_config, plot_model_comparison_plotly


def render(
    df: pd.DataFrame,
    data_report: dict[str, Any],
    exp_phase_result: dict[str, Any],
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
    comparison: dict[str, Any],
) -> None:
    """Render the Home Dashboard page."""
    render_animated_hero()
    render_data_source_banner(data_report)

    stats = data_report.get("stats", {})
    n_obs = stats.get("n_observations", len(df))
    init_od = stats.get("initial_od_avg", float(df["Average_OD600"].iloc[0]))

    exp_mu = (
        f"{exp_phase_result['growth_rate']:.4f} h⁻¹"
        if exp_phase_result.get("success")
        else "Unavailable"
    )
    exp_sub = (
        f"Log phase (t ≤ {exp_phase_result['fit_end_time']:.1f} h)"
        if exp_phase_result.get("success")
        else "Fit did not converge"
    )

    k_val = (
        f"{log_result['carrying_capacity']:.4f} OD600"
        if log_result.get("success")
        else "Unavailable"
    )
    k_sub = (
        f"Logistic r = {log_result['growth_rate']:.4f} h⁻¹"
        if log_result.get("success")
        else "Fit did not converge"
    )

    best_model = comparison.get("best_model", "Unavailable")
    best_r2 = comparison.get("best_r2")
    best_rmse = comparison.get("best_rmse")
    r2_str = f"{best_r2:.4f}" if best_r2 is not None and pd.notna(best_r2) else "N/A"
    rmse_str = f"RMSE: {best_rmse:.4f}" if best_rmse is not None and pd.notna(best_rmse) else "Check dataset"

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Total Data Observations</div>
                <div class="kpi-value">{n_obs}</div>
                <div class="kpi-sub">Span: {stats.get('time_min', 0):.1f} – {stats.get('time_max', 0):.1f} hours (3 repeats)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Average Initial Optical Density</div>
                <div class="kpi-value">{init_od:.4f}</div>
                <div class="kpi-sub">Mean OD600 at t = {stats.get('time_min', 0):.1f} h</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Estimated Exponential Growth Rate (μ)</div>
                <div class="kpi-value">{exp_mu}</div>
                <div class="kpi-sub">{exp_sub}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Estimated Carrying Capacity (K)</div>
                <div class="kpi-value">{k_val}</div>
                <div class="kpi-sub">{k_sub}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Best-Fitting Mathematical Model</div>
                <div class="kpi-value">{best_model}</div>
                <div class="kpi-sub">Selected dynamically via R² &amp; RMSE</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Model Accuracy Score (R²)</div>
                <div class="kpi-value">{r2_str}</div>
                <div class="kpi-sub">{rmse_str}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_intro, col_nav = st.columns([1.45, 1.0], gap="large")
    with col_intro:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#38BDF8;">About Bacterial Population Growth Modelling</h4>
                <p style="color:#CBD5E1; font-size:0.93rem; line-height:1.65; margin-bottom:0.55rem;">
                    In microbiology, bacterial density is commonly tracked over time using <b>Optical Density at 600 nm (OD600)</b>.
                    During early culture stages when nutrients are abundant, cells divide at a rate proportional to population size,
                    producing <b>exponential growth</b>.
                </p>
                <p style="color:#CBD5E1; font-size:0.93rem; line-height:1.65; margin-bottom:0;">
                    As nutrients deplete and metabolic byproducts accumulate, division slows and approaches an environmental ceiling
                    known as the <b>carrying capacity (K)</b>, captured by the <b>logistic growth model</b>. BioGrowth Lab fits both
                    models to your replicate data and evaluates which equation better explains the observed trajectory.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_nav:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#A78BFA;">Quick Research Actions</h4>
                <p style="color:#94A3B8; font-size:0.86rem; margin-bottom:0.65rem;">
                    Jump directly to key analytical workflows:
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Upload Dataset", width='stretch', key="dash_go_upload"):
                st.session_state["current_page"] = "Data Upload"
                st.rerun()
            if st.button("Compare Models", width='stretch', key="dash_go_compare"):
                st.session_state["current_page"] = "Model Comparison"
                st.rerun()
        with b2:
            if st.button("Run Prediction", width='stretch', key="dash_go_predict"):
                st.session_state["current_page"] = "Growth Prediction"
                st.rerun()
            if st.button("Download PDF Report", width='stretch', key="dash_go_reports"):
                st.session_state["current_page"] = "Download Reports"
                st.rerun()

    st.markdown("### Live Model Fit Snapshot")
    fig = plot_model_comparison_plotly(
        df["Time"].to_numpy(),
        df["Average_OD600"].to_numpy(),
        exp_full_result,
        log_result,
    )
    st.plotly_chart(fig, width='stretch', config=get_plotly_config("biogrowth_dashboard_snapshot"))

    if comparison.get("success"):
        st.info(f"**Model Selection Summary:** {comparison['explanation']}")
