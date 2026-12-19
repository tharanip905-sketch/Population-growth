"""Logistic Growth Model page."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.ui_theme import render_data_source_banner, render_page_header
from utils.visualizations import (
    get_plotly_config,
    plot_logistic_fit_plotly,
    render_logistic_fit_png,
)


def render(
    df: pd.DataFrame,
    data_report: dict[str, Any],
    log_result: dict[str, Any],
) -> None:
    """Render the Logistic Growth Model page."""
    render_page_header(
        "Logistic Growth Model",
        "Fits N(t) = K / (1 + ((K - N0) / N0) × exp(-rt)) across the full growth trajectory using "
        "bounded non-linear optimization (scipy.optimize.curve_fit).",
        badge="MATHEMATICAL MODEL 2",
    )
    render_data_source_banner(data_report)

    st.markdown(
        """
        <div class="equation-box">
            N(t) = K / (1 + ((K - N0) / N0) × exp(-rt)) &nbsp;&nbsp;|&nbsp;&nbsp;
            <span style="color:#94A3B8; font-size:0.86rem;">
                N0 = Initial OD600 &nbsp;•&nbsp; K = Carrying capacity &nbsp;•&nbsp; r = Logistic growth rate (h⁻¹)
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not log_result.get("success"):
        st.error(log_result.get("error", "Logistic model fitting failed."))
        return

    for warn in log_result.get("warnings", []):
        st.warning(warn)

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(
        "Initial Population (N0)",
        f"{log_result['n0']:.4f}",
        help="Estimated initial optical density at t = 0.",
    )
    m2.metric(
        "Logistic Growth Rate (r)",
        f"{log_result['growth_rate']:.4f} h⁻¹",
        help="Intrinsic growth rate constant r.",
    )
    m3.metric(
        "Carrying Capacity (K)",
        f"{log_result['carrying_capacity']:.4f}",
        help="Asymptotic maximum population supported by the environment.",
    )
    m4.metric(
        "Model R² Score",
        f"{log_result['r2']:.4f}",
        help="Proportion of variance in observed OD600 explained by the logistic fit.",
    )
    m5.metric(
        "Model RMSE",
        f"{log_result['rmse']:.4f}",
        help="Root Mean Squared Error in OD600 units.",
    )

    inflection = log_result.get("inflection_time")
    max_rate = log_result.get("max_growth_rate")
    col_a, col_b, col_dl = st.columns([1.2, 1.2, 1.0])
    with col_a:
        st.metric(
            "Inflection Time (t_mid)",
            f"{inflection:.2f} h" if inflection is not None else "N/A",
            help="Time where growth rate peaks and population reaches K/2.",
        )
    with col_b:
        st.metric(
            "Peak Growth Velocity (rK / 4)",
            f"{max_rate:.4f} OD600/h" if max_rate is not None else "N/A",
            help="Maximum instantaneous change dN/dt at the inflection point.",
        )
    with col_dl:
        st.write("")
        st.download_button(
            label="Download Logistic Graph (PNG)",
            data=render_logistic_fit_png(log_result),
            file_name="biogrowth_logistic_fit.png",
            mime="image/png",
            width='stretch',
        )

    fig = plot_logistic_fit_plotly(log_result)
    st.plotly_chart(fig, width='stretch', config=get_plotly_config("biogrowth_logistic_fit"))

    st.markdown("### Predicted Population vs Observed Average")
    pred_df = pd.DataFrame(
        {
            "Time (h)": log_result["t_all"],
            "Observed Average OD600": log_result["y_all"],
            "Predicted Logistic OD600": log_result["y_pred_all"],
            "Residual (Obs - Pred)": log_result["y_all"] - log_result["y_pred_all"],
        }
    )
    st.dataframe(
        pred_df.style.format(
            {
                "Time (h)": "{:.2f}",
                "Observed Average OD600": "{:.4f}",
                "Predicted Logistic OD600": "{:.4f}",
                "Residual (Obs - Pred)": "{:+.4f}",
            }
        ),
        width='stretch',
        hide_index=True,
    )
