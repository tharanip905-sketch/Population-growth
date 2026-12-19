"""Exponential Growth Model page."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from models.exponential import fit_exponential_model
from utils.ui_theme import render_data_source_banner, render_page_header
from utils.visualizations import (
    get_plotly_config,
    plot_exponential_fit_plotly,
    render_exponential_fit_png,
)


def render(
    df: pd.DataFrame,
    data_report: dict[str, Any],
    exp_phase_result: dict[str, Any],
) -> None:
    """Render the Exponential Growth Model page."""
    render_page_header(
        "Exponential Growth Model",
        "Fits N(t) = N0 × exp(μt) using non-linear least-squares regression (scipy.optimize.curve_fit), "
        "targeting the active exponential growth phase.",
        badge="MATHEMATICAL MODEL 1",
    )
    render_data_source_banner(data_report)

    st.markdown(
        """
        <div class="equation-box">
            N(t) = N0 × exp(μt) &nbsp;&nbsp;|&nbsp;&nbsp;
            <span style="color:#94A3B8; font-size:0.88rem;">
                N0 = Initial OD600 &nbsp;•&nbsp; μ = Exponential growth rate (h⁻¹) &nbsp;•&nbsp; t = Time (h)
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    t_vals = df["Time"].to_numpy()
    y_vals = df["Average_OD600"].to_numpy()

    col_opt1, col_opt2, col_opt3 = st.columns([1.2, 1.3, 1.0])
    with col_opt1:
        fit_mode = st.radio(
            "Fitting Window",
            options=["Auto Growth Phase", "Custom Growth-Phase Cutoff", "Full Culture Period"],
            index=0,
            help="Fitting primarily to the active growth phase yields the true log-phase growth rate μ.",
        )
    with col_opt2:
        show_extrap = st.checkbox(
            "Show Unlimited Exponential Extrapolation",
            value=True,
            help="Illustrates how unlimited exponential growth diverges from real stationary cultures.",
        )
    with col_opt3:
        custom_cutoff = None
        if fit_mode == "Custom Growth-Phase Cutoff" and len(t_vals) >= 4:
            default_end = (
                float(exp_phase_result.get("fit_end_time", t_vals[-1]))
                if exp_phase_result.get("success")
                else float(t_vals[len(t_vals) // 2])
            )
            custom_cutoff = st.select_slider(
                "Growth Phase End Time (h)",
                options=[float(v) for v in t_vals[2:]],
                value=min([float(v) for v in t_vals[2:]], key=lambda x: abs(x - default_end)),
            )

    if fit_mode == "Auto Growth Phase":
        active_res = exp_phase_result
    elif fit_mode == "Custom Growth-Phase Cutoff":
        with st.spinner("Fitting Exponential model to selected growth phase..."):
            active_res = fit_exponential_model(t_vals, y_vals, growth_phase_only=True, custom_end_time=custom_cutoff)
    else:
        with st.spinner("Fitting Exponential model to full culture period..."):
            active_res = fit_exponential_model(t_vals, y_vals, growth_phase_only=False)

    if not active_res.get("success"):
        st.error(active_res.get("error", "Exponential model fitting failed."))
        return

    for warn in active_res.get("warnings", []):
        st.warning(warn)

    # Metrics row
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(
        "Initial Population (N0)",
        f"{active_res['n0']:.4f}",
        help="Estimated OD600 at t = 0 from curve_fit.",
    )
    m2.metric(
        "Growth Rate (μ)",
        f"{active_res['growth_rate']:.4f} h⁻¹",
        help="Intrinsic exponential growth rate parameter μ.",
    )
    doubling_str = (
        f"{active_res['doubling_time']:.2f} h"
        if active_res.get("doubling_time") is not None
        else "N/A"
    )
    m3.metric(
        "Doubling Time (td)",
        doubling_str,
        help="Time required for population to double: ln(2) / μ.",
    )
    m4.metric(
        "Model R² Score",
        f"{active_res['r2']:.4f}",
        help="Coefficient of determination over the fitted time domain.",
    )
    m5.metric(
        "Model RMSE",
        f"{active_res['rmse']:.4f}",
        help="Root Mean Squared Error (OD600 units) over the fitted domain.",
    )

    if active_res.get("growth_phase_only"):
        st.info(
            f"**Active Growth Phase:** {active_res['phase_info']['reason']} "
            f"(Fitted on **{active_res['n_fit_points']}** observations from "
            f"t = {active_res['fit_start_time']:.2f} h to {active_res['fit_end_time']:.2f} h)."
        )

    col_dl, _ = st.columns([1.0, 2.5])
    with col_dl:
        st.download_button(
            label="Download Exponential Graph (PNG)",
            data=render_exponential_fit_png(active_res),
            file_name="biogrowth_exponential_fit.png",
            mime="image/png",
            width='stretch',
        )

    fig = plot_exponential_fit_plotly(df, active_res, show_extrapolation=show_extrap)
    st.plotly_chart(fig, width='stretch', config=get_plotly_config("biogrowth_exponential_fit"))

    st.markdown(
        """
        <div class="bio-card">
            <h4 style="margin-top:0; color:#F472B6;">Why Unlimited Exponential Growth Is Unrealistic Over the Full Culture Period</h4>
            <p style="color:#CBD5E1; font-size:0.92rem; line-height:1.65; margin-bottom:0;">
                The exponential model assumes constant per-capita reproduction with infinite nutrients and zero toxic waste accumulation.
                While it accurately describes the early <b>log (exponential) growth phase</b>, unlimited exponential growth is not realistic over
                the entire culture period: as substrates are consumed and metabolic byproducts accumulate, cellular division decelerates and
                eventually plateaus at the stationary phase.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Predicted Population vs Observed Average")
    pred_df = pd.DataFrame(
        {
            "Time (h)": active_res["t_all"],
            "Observed Average OD600": active_res["y_all"],
            "Predicted Exponential OD600": active_res["y_pred_all"],
            "Residual (Obs - Pred)": active_res["y_all"] - active_res["y_pred_all"],
        }
    )
    st.dataframe(
        pred_df.style.format(
            {
                "Time (h)": "{:.2f}",
                "Observed Average OD600": "{:.4f}",
                "Predicted Exponential OD600": "{:.4f}",
                "Residual (Obs - Pred)": "{:+.4f}",
            }
        ),
        width='stretch',
        hide_index=True,
    )
