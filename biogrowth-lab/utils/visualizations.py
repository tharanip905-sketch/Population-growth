"""Interactive Plotly and publication-grade Matplotlib visualizations for BioGrowth Lab."""

from __future__ import annotations

import io
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from models.exponential import exponential_growth
from models.logistic import logistic_growth

# Consistent scientific dark-navy palette
NAVY_BG = "#0B1020"
PANEL_BG = "rgba(17, 24, 48, 0.72)"
GRID_COLOR = "rgba(148, 163, 184, 0.14)"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

COLOR_REPEAT_1 = "#38BDF8"  # Electric blue
COLOR_REPEAT_2 = "#A855F7"  # Purple
COLOR_REPEAT_3 = "#2DD4BF"  # Cyan/teal
COLOR_AVERAGE = "#F8FAFC"   # Crisp white
COLOR_EXP = "#F472B6"       # Vibrant magenta/pink for exponential curve
COLOR_LOG = "#22D3EE"       # Bright cyan for logistic curve
COLOR_PRED = "#8B5CF6"      # Violet for simulation prediction


def _base_plotly_layout(title: str, x_title: str, y_title: str, height: int = 470) -> dict[str, Any]:
    return {
        "title": {
            "text": title,
            "font": {"size": 18, "color": TEXT_PRIMARY, "family": "Inter, Segoe UI, sans-serif"},
            "x": 0.02,
            "xanchor": "left",
        },
        "paper_bgcolor": "rgba(11, 16, 32, 0.0)",
        "plot_bgcolor": PANEL_BG,
        "font": {"color": TEXT_PRIMARY, "family": "Inter, Segoe UI, sans-serif"},
        "height": height,
        "margin": {"l": 60, "r": 25, "t": 60, "b": 55},
        "hovermode": "x unified",
        "hoverlabel": {
            "bgcolor": "#111830",
            "bordercolor": "#38BDF8",
            "font": {"color": TEXT_PRIMARY, "size": 12},
        },
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1.0,
            "bgcolor": "rgba(11, 16, 32, 0.5)",
            "bordercolor": "rgba(56, 189, 248, 0.25)",
            "borderwidth": 1,
            "font": {"size": 12, "color": TEXT_PRIMARY},
        },
        "xaxis": {
            "title": {"text": x_title, "font": {"size": 13, "color": "#CBD5E1"}},
            "gridcolor": GRID_COLOR,
            "zerolinecolor": "rgba(148, 163, 184, 0.25)",
            "linecolor": "rgba(148, 163, 184, 0.3)",
            "tickfont": {"color": TEXT_MUTED},
        },
        "yaxis": {
            "title": {"text": y_title, "font": {"size": 13, "color": "#CBD5E1"}},
            "gridcolor": GRID_COLOR,
            "zerolinecolor": "rgba(148, 163, 184, 0.25)",
            "linecolor": "rgba(148, 163, 184, 0.3)",
            "tickfont": {"color": TEXT_MUTED},
        },
    }


def get_plotly_config(filename: str) -> dict[str, Any]:
    return {
        "displaylogo": False,
        "responsive": True,
        "scrollZoom": True,
        "toImageButtonOptions": {
            "format": "png",
            "filename": filename,
            "height": 700,
            "width": 1150,
            "scale": 2,
        },
    }


def plot_growth_curves_plotly(df: pd.DataFrame, show_std_band: bool = True) -> go.Figure:
    """Create interactive Plotly graph showing Repeat 1, 2, 3 and Average OD600 curve."""
    fig = go.Figure()
    t = df["Time"]

    if show_std_band and "Std_OD600" in df.columns:
        upper = df["Average_OD600"] + df["Std_OD600"]
        lower = np.maximum(df["Average_OD600"] - df["Std_OD600"], 0.0)
        fig.add_trace(
            go.Scatter(
                x=pd.concat([t, t[::-1]]),
                y=pd.concat([upper, lower[::-1]]),
                fill="toself",
                fillcolor="rgba(56, 189, 248, 0.10)",
                line={"color": "rgba(255,255,255,0)"},
                hoverinfo="skip",
                showlegend=True,
                name="±1 SD Band",
            )
        )

    repeats = [
        ("Repeat_1", "Repeat 1", COLOR_REPEAT_1, "dot"),
        ("Repeat_2", "Repeat 2", COLOR_REPEAT_2, "dash"),
        ("Repeat_3", "Repeat 3", COLOR_REPEAT_3, "dashdot"),
    ]
    for col, label, color, dash in repeats:
        fig.add_trace(
            go.Scatter(
                x=t,
                y=df[col],
                mode="lines+markers",
                name=label,
                line={"color": color, "width": 2.0, "dash": dash},
                marker={"size": 6, "color": color},
                hovertemplate=f"{label}: %{{y:.4f}} OD600<extra></extra>",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=t,
            y=df["Average_OD600"],
            mode="lines+markers",
            name="Average Growth Curve",
            line={"color": COLOR_AVERAGE, "width": 3.4},
            marker={"size": 7, "color": "#38BDF8", "line": {"width": 1.5, "color": COLOR_AVERAGE}},
            hovertemplate="Average: %{y:.4f} OD600<extra></extra>",
        )
    )

    fig.update_layout(
        **_base_plotly_layout(
            title="Bacterial Growth Curves Across Experimental Repeats",
            x_title="Time (hours)",
            y_title="Optical Density (OD600)",
        )
    )
    return fig


def plot_exponential_fit_plotly(
    df: pd.DataFrame,
    exp_result: dict[str, Any],
    show_extrapolation: bool = True,
) -> go.Figure:
    """Plot observed average data together with fitted exponential curve."""
    fig = go.Figure()
    t_all = exp_result["t_all"]
    y_all = exp_result["y_all"]
    t_fit = exp_result["t_fit"]
    n0 = exp_result["n0"]
    mu = exp_result["growth_rate"]

    if exp_result.get("growth_phase_only") and len(t_fit) < len(t_all):
        fig.add_vrect(
            x0=float(t_fit[0]),
            x1=float(t_fit[-1]),
            fillcolor="rgba(56, 189, 248, 0.10)",
            layer="below",
            line_width=1,
            line_dash="dot",
            line_color="rgba(56, 189, 248, 0.45)",
            annotation_text="Fitted Growth Phase",
            annotation_position="top left",
            annotation_font_color="#38BDF8",
        )

    fig.add_trace(
        go.Scatter(
            x=t_all,
            y=y_all,
            mode="markers",
            name="Observed Average (OD600)",
            marker={"size": 9, "color": "#38BDF8", "line": {"width": 1.5, "color": "#F8FAFC"}},
            hovertemplate="Observed: %{y:.4f} OD600<extra></extra>",
        )
    )

    # Smooth curve across fitted growth phase
    t_smooth_fit = np.linspace(float(t_fit[0]), float(t_fit[-1]), 120)
    y_smooth_fit = exponential_growth(t_smooth_fit, n0, mu)

    fig.add_trace(
        go.Scatter(
            x=t_smooth_fit,
            y=y_smooth_fit,
            mode="lines",
            name="Exponential Fit (Growth Phase)" if exp_result.get("growth_phase_only") else "Exponential Fit",
            line={"color": COLOR_EXP, "width": 3.2},
            hovertemplate="Exp Fit: %{y:.4f} OD600<extra></extra>",
        )
    )

    # Optional projection beyond growth phase, clipped cleanly so y-axis stays readable
    if show_extrapolation and exp_result.get("growth_phase_only") and float(t_fit[-1]) < float(t_all[-1]):
        t_extrap = np.linspace(float(t_fit[-1]), float(t_all[-1]), 80)
        y_extrap = exponential_growth(t_extrap, n0, mu)
        y_cap = max(float(np.max(y_all)) * 2.5, 2.0)
        visible_mask = y_extrap <= y_cap
        if np.any(visible_mask):
            fig.add_trace(
                go.Scatter(
                    x=t_extrap[visible_mask],
                    y=y_extrap[visible_mask],
                    mode="lines",
                    name="Unlimited Exp Projection (Unrealistic)",
                    line={"color": "#FB7185", "width": 2.2, "dash": "dash"},
                    hovertemplate="Projected Exp: %{y:.4f} OD600<extra></extra>",
                )
            )

    fig.update_layout(
        **_base_plotly_layout(
            title="Exponential Growth Model Fit vs Observed Average OD600",
            x_title="Time (hours)",
            y_title="Optical Density (OD600)",
        )
    )
    return fig


def plot_logistic_fit_plotly(log_result: dict[str, Any]) -> go.Figure:
    """Plot observed average data together with fitted logistic curve and carrying capacity."""
    fig = go.Figure()
    t_all = log_result["t_all"]
    y_all = log_result["y_all"]
    n0 = log_result["n0"]
    k = log_result["carrying_capacity"]
    r = log_result["growth_rate"]

    t_smooth = np.linspace(float(t_all[0]), float(t_all[-1]), 180)
    y_smooth = logistic_growth(t_smooth, n0, k, r)

    fig.add_hline(
        y=k,
        line_dash="dash",
        line_color="rgba(168, 85, 247, 0.75)",
        annotation_text=f"Carrying Capacity K = {k:.4f}",
        annotation_position="bottom right",
        annotation_font_color="#C4B5FD",
    )

    fig.add_trace(
        go.Scatter(
            x=t_all,
            y=y_all,
            mode="markers",
            name="Observed Average (OD600)",
            marker={"size": 9, "color": "#38BDF8", "line": {"width": 1.5, "color": "#F8FAFC"}},
            hovertemplate="Observed: %{y:.4f} OD600<extra></extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=t_smooth,
            y=y_smooth,
            mode="lines",
            name="Logistic Fitted Curve",
            line={"color": COLOR_LOG, "width": 3.4},
            hovertemplate="Logistic Fit: %{y:.4f} OD600<extra></extra>",
        )
    )

    fig.update_layout(
        **_base_plotly_layout(
            title="Logistic Growth Model Fit vs Observed Average OD600",
            x_title="Time (hours)",
            y_title="Optical Density (OD600)",
        )
    )
    return fig


def plot_model_comparison_plotly(
    t_all: np.ndarray,
    y_all: np.ndarray,
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
) -> go.Figure:
    """Plot Observed Average, Exponential Fitted Curve, and Logistic Fitted Curve together."""
    fig = go.Figure()
    t_smooth = np.linspace(float(t_all[0]), float(t_all[-1]), 200)

    fig.add_trace(
        go.Scatter(
            x=t_all,
            y=y_all,
            mode="markers",
            name="Observed Average Data",
            marker={"size": 9, "color": "#F8FAFC", "line": {"width": 1.8, "color": "#38BDF8"}},
            hovertemplate="Observed: %{y:.4f} OD600<extra></extra>",
        )
    )

    if exp_full_result.get("success"):
        y_exp_smooth = exponential_growth(
            t_smooth, exp_full_result["n0"], exp_full_result["growth_rate"]
        )
        fig.add_trace(
            go.Scatter(
                x=t_smooth,
                y=y_exp_smooth,
                mode="lines",
                name=f"Exponential Model (R² = {exp_full_result['full_r2']:.4f})",
                line={"color": COLOR_EXP, "width": 3.0, "dash": "dash"},
                hovertemplate="Exponential: %{y:.4f} OD600<extra></extra>",
            )
        )

    if log_result.get("success"):
        y_log_smooth = logistic_growth(
            t_smooth,
            log_result["n0"],
            log_result["carrying_capacity"],
            log_result["growth_rate"],
        )
        fig.add_trace(
            go.Scatter(
                x=t_smooth,
                y=y_log_smooth,
                mode="lines",
                name=f"Logistic Model (R² = {log_result['r2']:.4f})",
                line={"color": COLOR_LOG, "width": 3.4},
                hovertemplate="Logistic: %{y:.4f} OD600<extra></extra>",
            )
        )

    fig.update_layout(
        **_base_plotly_layout(
            title="Model Comparison: Exponential vs Logistic Growth",
            x_title="Time (hours)",
            y_title="Optical Density (OD600)",
            height=500,
        )
    )
    return fig


def plot_prediction_plotly(
    t_pred: np.ndarray,
    y_pred: np.ndarray,
    model_type: str,
    carrying_capacity: float | None = None,
    observed_df: pd.DataFrame | None = None,
) -> go.Figure:
    """Plot deterministic model-based growth simulation vs optional observed data."""
    fig = go.Figure()

    if observed_df is not None and not observed_df.empty:
        fig.add_trace(
            go.Scatter(
                x=observed_df["Time"],
                y=observed_df["Average_OD600"],
                mode="markers",
                name="Observed Dataset Average (Reference)",
                marker={"size": 7, "color": "rgba(148, 163, 184, 0.75)", "symbol": "circle-open", "line": {"width": 2}},
                hovertemplate="Observed Avg: %{y:.4f} OD600<extra></extra>",
            )
        )

    if model_type == "Logistic" and carrying_capacity is not None:
        fig.add_hline(
            y=carrying_capacity,
            line_dash="dot",
            line_color="rgba(168, 85, 247, 0.75)",
            annotation_text=f"Simulated K = {carrying_capacity:.3f}",
            annotation_position="bottom right",
            annotation_font_color="#C4B5FD",
        )

    fig.add_trace(
        go.Scatter(
            x=t_pred,
            y=y_pred,
            mode="lines",
            name=f"Model-Based Prediction ({model_type})",
            line={"color": COLOR_PRED if model_type == "Exponential" else COLOR_LOG, "width": 3.5},
            fill="tozeroy",
            fillcolor="rgba(56, 189, 248, 0.08)",
            hovertemplate="Predicted: %{y:.4f} OD600<extra></extra>",
        )
    )

    fig.update_layout(
        **_base_plotly_layout(
            title=f"Simulated Bacterial Growth Trajectory ({model_type} Equation)",
            x_title="Prediction Time (hours)",
            y_title="Predicted Optical Density (OD600)",
            height=480,
        )
    )
    return fig


# ---------------------------------------------------------------------------
# Matplotlib Publication Figures (for PNG download & ReportLab PDF inclusion)
# ---------------------------------------------------------------------------

def _style_mpl_ax(ax: plt.Axes, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_facecolor("#111830")
    ax.figure.patch.set_facecolor("#0B1020")
    ax.set_title(title, color="#F8FAFC", fontsize=12, fontweight="bold", pad=10, loc="left")
    ax.set_xlabel(xlabel, color="#CBD5E1", fontsize=10)
    ax.set_ylabel(ylabel, color="#CBD5E1", fontsize=10)
    ax.tick_params(colors="#94A3B8", labelsize=9)
    ax.grid(True, linestyle="--", alpha=0.2, color="#94A3B8")
    for spine in ax.spines.values():
        spine.set_color("#334155")


def _fig_to_png_bytes(fig: plt.Figure, dpi: int = 200) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def render_growth_curves_png(df: pd.DataFrame) -> bytes:
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    t = df["Time"].to_numpy()
    ax.plot(t, df["Repeat_1"], linestyle=":", marker="o", markersize=4, color=COLOR_REPEAT_1, label="Repeat 1", linewidth=1.6)
    ax.plot(t, df["Repeat_2"], linestyle="--", marker="s", markersize=4, color=COLOR_REPEAT_2, label="Repeat 2", linewidth=1.6)
    ax.plot(t, df["Repeat_3"], linestyle="-.", marker="^", markersize=4, color=COLOR_REPEAT_3, label="Repeat 3", linewidth=1.6)
    ax.plot(t, df["Average_OD600"], linestyle="-", marker="o", markersize=5, color=COLOR_AVERAGE, label="Average Growth Curve", linewidth=2.6)
    if "Std_OD600" in df.columns:
        avg = df["Average_OD600"].to_numpy()
        std = df["Std_OD600"].to_numpy()
        ax.fill_between(t, np.maximum(avg - std, 0.0), avg + std, color="#38BDF8", alpha=0.12)
    _style_mpl_ax(ax, "Bacterial Growth Curves (Replicates & Average)", "Time (hours)", "Optical Density (OD600)")
    leg = ax.legend(facecolor="#0B1020", edgecolor="#334155", labelcolor="#F8FAFC", fontsize=8.5, ncol=2)
    leg.get_frame().set_alpha(0.85)
    return _fig_to_png_bytes(fig)


def render_exponential_fit_png(exp_result: dict[str, Any]) -> bytes:
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    t_all = exp_result["t_all"]
    y_all = exp_result["y_all"]
    t_fit = exp_result["t_fit"]
    n0 = exp_result["n0"]
    mu = exp_result["growth_rate"]

    ax.scatter(t_all, y_all, color="#38BDF8", edgecolor="#F8FAFC", s=45, zorder=4, label="Observed Average")
    t_smooth = np.linspace(float(t_fit[0]), float(t_fit[-1]), 120)
    ax.plot(t_smooth, exponential_growth(t_smooth, n0, mu), color=COLOR_EXP, linewidth=2.5, label=f"Exponential Fit (R²={exp_result['r2']:.4f})")

    if exp_result.get("growth_phase_only") and float(t_fit[-1]) < float(t_all[-1]):
        ax.axvspan(float(t_fit[0]), float(t_fit[-1]), color="#38BDF8", alpha=0.10, label="Active Growth Phase")
        t_ext = np.linspace(float(t_fit[-1]), float(t_all[-1]), 80)
        y_ext = exponential_growth(t_ext, n0, mu)
        cap = max(float(np.max(y_all)) * 2.5, 2.0)
        mask = y_ext <= cap
        if np.any(mask):
            ax.plot(t_ext[mask], y_ext[mask], linestyle="--", color="#FB7185", linewidth=1.8, label="Unlimited Projection")

    _style_mpl_ax(ax, "Exponential Growth Model Fit", "Time (hours)", "Optical Density (OD600)")
    ax.legend(facecolor="#0B1020", edgecolor="#334155", labelcolor="#F8FAFC", fontsize=8.5)
    return _fig_to_png_bytes(fig)


def render_logistic_fit_png(log_result: dict[str, Any]) -> bytes:
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    t_all = log_result["t_all"]
    y_all = log_result["y_all"]
    n0 = log_result["n0"]
    k = log_result["carrying_capacity"]
    r = log_result["growth_rate"]

    ax.scatter(t_all, y_all, color="#38BDF8", edgecolor="#F8FAFC", s=45, zorder=4, label="Observed Average")
    t_smooth = np.linspace(float(t_all[0]), float(t_all[-1]), 160)
    ax.plot(t_smooth, logistic_growth(t_smooth, n0, k, r), color=COLOR_LOG, linewidth=2.6, label=f"Logistic Fit (R²={log_result['r2']:.4f})")
    ax.axhline(k, linestyle="--", color="#A855F7", linewidth=1.5, label=f"Carrying Capacity K={k:.4f}")

    _style_mpl_ax(ax, "Logistic Growth Model Fit", "Time (hours)", "Optical Density (OD600)")
    ax.legend(facecolor="#0B1020", edgecolor="#334155", labelcolor="#F8FAFC", fontsize=8.5)
    return _fig_to_png_bytes(fig)


def render_comparison_png(
    t_all: np.ndarray,
    y_all: np.ndarray,
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
) -> bytes:
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    t_smooth = np.linspace(float(t_all[0]), float(t_all[-1]), 180)
    ax.scatter(t_all, y_all, color="#F8FAFC", edgecolor="#38BDF8", s=48, zorder=5, label="Observed Average Data")

    if exp_full_result.get("success"):
        y_exp = exponential_growth(t_smooth, exp_full_result["n0"], exp_full_result["growth_rate"])
        ax.plot(t_smooth, y_exp, linestyle="--", color=COLOR_EXP, linewidth=2.4, label=f"Exponential (R²={exp_full_result['full_r2']:.4f})")

    if log_result.get("success"):
        y_log = logistic_growth(t_smooth, log_result["n0"], log_result["carrying_capacity"], log_result["growth_rate"])
        ax.plot(t_smooth, y_log, linestyle="-", color=COLOR_LOG, linewidth=2.6, label=f"Logistic (R²={log_result['r2']:.4f})")

    _style_mpl_ax(ax, "Model Comparison: Exponential vs Logistic Growth", "Time (hours)", "Optical Density (OD600)")
    ax.legend(facecolor="#0B1020", edgecolor="#334155", labelcolor="#F8FAFC", fontsize=8.5)
    return _fig_to_png_bytes(fig)
