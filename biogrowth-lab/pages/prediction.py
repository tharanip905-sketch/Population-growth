"""Interactive Growth Prediction & Deterministic Simulation page."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import streamlit as st

from models.exponential import exponential_growth
from models.logistic import logistic_growth
from utils.ui_theme import render_page_header
from utils.visualizations import get_plotly_config, plot_prediction_plotly


def _get_defaults(
    df: pd.DataFrame,
    exp_phase_result: dict[str, Any],
    log_result: dict[str, Any],
) -> dict[str, Any]:
    if log_result.get("success"):
        n0_def = float(np.clip(log_result["n0"], 0.001, 5.0))
        rate_def = float(np.clip(log_result["growth_rate"], 0.05, 3.0))
        k_def = float(np.clip(log_result["carrying_capacity"], 0.2, 10.0))
        model_def = "Logistic"
    elif exp_phase_result.get("success"):
        n0_def = float(np.clip(exp_phase_result["n0"], 0.001, 5.0))
        rate_def = float(np.clip(exp_phase_result["growth_rate"], 0.05, 3.0))
        k_def = 1.85
        model_def = "Exponential"
    else:
        n0_def = float(np.clip(df["Average_OD600"].iloc[0], 0.001, 5.0))
        rate_def = 0.65
        k_def = 1.85
        model_def = "Logistic"

    t_max_def = float(max(round(df["Time"].max() * 1.25, 1), 12.0))
    return {
        "pred_model_type": model_def,
        "pred_n0": round(n0_def, 4),
        "pred_rate": round(rate_def, 3),
        "pred_k": round(k_def, 3),
        "pred_t_max": float(min(t_max_def, 48.0)),
        "pred_step": 0.5,
        "pred_show_obs": True,
    }


def render(
    df: pd.DataFrame,
    exp_phase_result: dict[str, Any],
    log_result: dict[str, Any],
) -> None:
    """Render the Growth Prediction & Simulation page."""
    render_page_header(
        "Growth Prediction & Simulation",
        "Simulate future bacterial population trajectories deterministically using the Exponential or Logistic "
        "mathematical equation and custom biological parameters.",
        badge="PREDICTION ENGINE",
    )

    defaults = _get_defaults(df, exp_phase_result, log_result)
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    def _reset_params() -> None:
        fresh = _get_defaults(df, exp_phase_result, log_result)
        for k, v in fresh.items():
            st.session_state[k] = v

    st.info(
        "**Distinction Notice:** Curves generated below are deterministic **model-based predictions** computed directly "
        "from mathematical growth equations — distinct from observed experimental measurements."
    )

    col_ctrl, col_viz = st.columns([1.0, 1.85], gap="large")

    with col_ctrl:
        st.markdown("#### Simulation Parameters")
        model_type = st.radio(
            "Mathematical Model",
            options=["Logistic", "Exponential"],
            key="pred_model_type",
            horizontal=True,
            help="Choose Logistic for resource-limited environments or Exponential for unlimited growth.",
        )

        n0_val = st.number_input(
            "Initial OD600 (N0)",
            min_value=0.001,
            max_value=5.0,
            step=0.01,
            format="%.4f",
            key="pred_n0",
            help="Starting optical density at t = 0 hours.",
        )

        rate_label = "Logistic Growth Rate r (h⁻¹)" if model_type == "Logistic" else "Exponential Growth Rate μ (h⁻¹)"
        rate_val = st.slider(
            rate_label,
            min_value=0.02,
            max_value=3.0,
            step=0.01,
            key="pred_rate",
            help="Intrinsic rate of population increase per hour.",
        )

        if model_type == "Logistic":
            k_val = st.slider(
                "Carrying Capacity K (OD600)",
                min_value=max(float(n0_val) + 0.05, 0.2),
                max_value=10.0,
                step=0.05,
                key="pred_k",
                help="Maximum population density supported by the environment.",
            )
        else:
            k_val = None
            st.caption("Carrying capacity (K) is not applicable in the Exponential model.")

        t_max_val = st.slider(
            "Prediction Time Range (hours)",
            min_value=2.0,
            max_value=48.0,
            step=1.0,
            key="pred_t_max",
            help="Total duration of forward simulation starting at t = 0.",
        )

        t_step = st.selectbox(
            "Time Resolution (hours)",
            options=[0.25, 0.5, 1.0],
            key="pred_step",
            help="Time interval between simulated points.",
        )

        show_obs = st.checkbox(
            "Overlay Observed Average Data (Reference)",
            key="pred_show_obs",
            help="Overlays active dataset average markers to visually separate observed measurements from predictions.",
        )

        st.button(
            "Reset to Fitted Parameters",
            on_click=_reset_params,
            width='stretch',
        )

    # Validate inputs & compute mathematical prediction
    t_pred = np.arange(0.0, float(t_max_val) + float(t_step) * 0.5, float(t_step))
    if model_type == "Logistic":
        if k_val is not None and k_val <= n0_val:
            st.warning("Carrying capacity K should be greater than Initial OD600 (N0) for net positive growth.")
        y_pred = logistic_growth(t_pred, float(n0_val), float(k_val), float(rate_val))
    else:
        y_pred = exponential_growth(t_pred, float(n0_val), float(rate_val))

    with col_viz:
        if model_type == "Exponential" and float(np.max(y_pred)) > 50.0:
            st.warning(
                f"Unlimited exponential growth reaches {float(np.max(y_pred)):.1f} OD600 at t = {t_max_val:.1f} h. "
                "Real spectrophotometer OD600 readings saturate well below this due to physical and biological limits."
            )

        m1, m2, m3 = st.columns(3)
        m1.metric("Start OD600 (t = 0)", f"{float(y_pred[0]):.4f}")
        m2.metric(f"End OD600 (t = {t_pred[-1]:.1f} h)", f"{float(y_pred[-1]):.4f}")
        if model_type == "Logistic" and k_val:
            pct_k = 100.0 * float(y_pred[-1]) / float(k_val)
            m3.metric("% of Carrying Capacity", f"{pct_k:.1f}%")
        else:
            td = np.log(2.0) / float(rate_val)
            m3.metric("Doubling Time", f"{td:.2f} h")

        fig = plot_prediction_plotly(
            t_pred=t_pred,
            y_pred=y_pred,
            model_type=model_type,
            carrying_capacity=k_val,
            observed_df=df if show_obs else None,
        )
        st.plotly_chart(fig, width='stretch', config=get_plotly_config("biogrowth_prediction"))

    pred_table = pd.DataFrame(
        {
            "Time (hours)": np.round(t_pred, 2),
            f"Model-Based Prediction ({model_type} OD600)": np.round(y_pred, 6),
        }
    )
    with st.expander("View & Export Generated Prediction Table"):
        st.dataframe(pred_table, width='stretch', hide_index=True)
        st.download_button(
            label="Download Simulated Trajectory (CSV)",
            data=pred_table.to_csv(index=False).encode("utf-8"),
            file_name=f"biogrowth_{model_type.lower()}_prediction.csv",
            mime="text/csv",
        )
