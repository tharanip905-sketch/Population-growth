"""Model Comparison page comparing Exponential and Logistic fits."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.ui_theme import render_data_source_banner, render_page_header
from utils.visualizations import (
    get_plotly_config,
    plot_model_comparison_plotly,
    render_comparison_png,
)


def render(
    df: pd.DataFrame,
    data_report: dict[str, Any],
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
    comparison: dict[str, Any],
) -> None:
    """Render the Model Comparison page."""
    render_page_header(
        "Model Comparison & Selection",
        "Compare Exponential and Logistic growth models side-by-side over the full observed dataset "
        "using R² and RMSE evaluation metrics.",
        badge="QUANTITATIVE COMPARISON",
    )
    render_data_source_banner(data_report)

    best_model = comparison.get("best_model", "Unavailable")
    explanation = comparison.get("explanation", "")

    if comparison.get("success"):
        st.markdown(
            f"""
            <div class="bio-card" style="border-color: rgba(34, 211, 238, 0.55); background: linear-gradient(120deg, rgba(17,24,48,0.85), rgba(14,45,70,0.65));">
                <div class="kpi-label" style="color:#22D3EE;">Automated Model Selection Result</div>
                <h3 style="margin:0.15rem 0 0.45rem 0; color:#FFFFFF;">Best-Fitting Model: {best_model}</h3>
                <p style="margin:0; color:#E2E8F0; font-size:0.95rem; line-height:1.6;">{explanation}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.error(explanation)

    col_dl, _ = st.columns([1.0, 2.5])
    with col_dl:
        png_bytes = render_comparison_png(
            df["Time"].to_numpy(),
            df["Average_OD600"].to_numpy(),
            exp_full_result,
            log_result,
        )
        st.download_button(
            label="Download Comparison Graph (PNG)",
            data=png_bytes,
            file_name="biogrowth_model_comparison.png",
            mime="image/png",
            width='stretch',
        )

    fig = plot_model_comparison_plotly(
        df["Time"].to_numpy(),
        df["Average_OD600"].to_numpy(),
        exp_full_result,
        log_result,
    )
    st.plotly_chart(fig, width='stretch', config=get_plotly_config("biogrowth_model_comparison"))

    st.markdown("### Side-by-Side Comparison Table")
    exp_ok = bool(exp_full_result.get("success"))
    log_ok = bool(log_result.get("success"))

    comparison_df = pd.DataFrame(
        [
            {
                "Metric": "Growth rate",
                "Exponential": f"{exp_full_result['growth_rate']:.4f} h⁻¹" if exp_ok else "Failed",
                "Logistic": f"{log_result['growth_rate']:.4f} h⁻¹" if log_ok else "Failed",
            },
            {
                "Metric": "Carrying capacity",
                "Exponential": "Not applicable",
                "Logistic": f"{log_result['carrying_capacity']:.4f} OD600" if log_ok else "Failed",
            },
            {
                "Metric": "R² score",
                "Exponential": f"{exp_full_result['full_r2']:.4f}" if exp_ok else "N/A",
                "Logistic": f"{log_result['r2']:.4f}" if log_ok else "N/A",
            },
            {
                "Metric": "RMSE",
                "Exponential": f"{exp_full_result['full_rmse']:.4f}" if exp_ok else "N/A",
                "Logistic": f"{log_result['rmse']:.4f}" if log_ok else "N/A",
            },
        ]
    )
    st.dataframe(comparison_df, width='stretch', hide_index=True)

    with st.expander("Extended Statistical Evaluation (MAE, AIC, BIC & Initial Population)"):
        ext_df = pd.DataFrame(
            [
                {
                    "Metric": "Initial Population Estimate (N0)",
                    "Exponential": f"{exp_full_result['n0']:.4f}" if exp_ok else "N/A",
                    "Logistic": f"{log_result['n0']:.4f}" if log_ok else "N/A",
                },
                {
                    "Metric": "Mean Absolute Error (MAE)",
                    "Exponential": f"{exp_full_result['full_mae']:.4f}" if exp_ok else "N/A",
                    "Logistic": f"{log_result['mae']:.4f}" if log_ok else "N/A",
                },
                {
                    "Metric": "Akaike Information Criterion (AIC)",
                    "Exponential": f"{exp_full_result['aic']:.2f}" if exp_ok else "N/A",
                    "Logistic": f"{log_result['aic']:.2f}" if log_ok else "N/A",
                },
                {
                    "Metric": "Bayesian Information Criterion (BIC)",
                    "Exponential": f"{exp_full_result['bic']:.2f}" if exp_ok else "N/A",
                    "Logistic": f"{log_result['bic']:.2f}" if log_ok else "N/A",
                },
            ]
        )
        st.dataframe(ext_df, width='stretch', hide_index=True)
        st.caption(
            "Both models are evaluated on the exact same full-curve observations for fair quantitative comparison. "
            "Lower RMSE/MAE/AIC/BIC and higher R² indicate superior fit."
        )
