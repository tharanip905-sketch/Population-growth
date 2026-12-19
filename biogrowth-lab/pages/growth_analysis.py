"""Growth Curve Analysis and Visualization page."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.ui_theme import render_data_source_banner, render_page_header
from utils.visualizations import (
    get_plotly_config,
    plot_growth_curves_plotly,
    render_growth_curves_png,
)


def render(df: pd.DataFrame, data_report: dict[str, Any]) -> None:
    """Render the Growth Curve Analysis page."""
    render_page_header(
        "Growth Curve Analysis",
        "Inspect individual experimental replicates (Repeat 1, Repeat 2, Repeat 3) alongside the computed "
        "Average Growth Curve and replicate variability.",
        badge="EXPLORATORY ANALYSIS",
    )
    render_data_source_banner(data_report)

    ctrl1, ctrl2 = st.columns([1.6, 1.0])
    with ctrl1:
        show_std_band = st.checkbox(
            "Show ±1 Standard Deviation Variability Band",
            value=True,
            help="Displays the replicate spread around the average OD600 curve at each time point.",
        )
    with ctrl2:
        png_bytes = render_growth_curves_png(df)
        st.download_button(
            label="Download Graph (PNG)",
            data=png_bytes,
            file_name="biogrowth_growth_curves.png",
            mime="image/png",
            width='stretch',
        )

    fig = plot_growth_curves_plotly(df, show_std_band=show_std_band)
    st.plotly_chart(fig, width='stretch', config=get_plotly_config("biogrowth_growth_curves"))

    st.caption(
        "Tip: Hover over any time point to inspect all replicate values simultaneously, drag to zoom, "
        "or double-click to reset axes."
    )

    st.markdown("### Replicate Summary Statistics")
    summary_rows = []
    for col, label in [
        ("Repeat_1", "Repeat 1"),
        ("Repeat_2", "Repeat 2"),
        ("Repeat_3", "Repeat 3"),
        ("Average_OD600", "Average Curve"),
    ]:
        summary_rows.append(
            {
                "Series": label,
                "Initial OD600": float(df[col].iloc[0]),
                "Final OD600": float(df[col].iloc[-1]),
                "Min OD600": float(df[col].min()),
                "Max OD600": float(df[col].max()),
                "Mean OD600": float(df[col].mean()),
            }
        )
    summary_df = pd.DataFrame(summary_rows)
    st.dataframe(
        summary_df.style.format(
            {
                "Initial OD600": "{:.4f}",
                "Final OD600": "{:.4f}",
                "Min OD600": "{:.4f}",
                "Max OD600": "{:.4f}",
                "Mean OD600": "{:.4f}",
            }
        ),
        width='stretch',
        hide_index=True,
    )
