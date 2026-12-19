"""Report Generation & Export page (PDF and CSV)."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.report_generator import generate_pdf_report, generate_results_csv
from utils.ui_theme import render_data_source_banner, render_page_header


def render(
    df: pd.DataFrame,
    data_report: dict[str, Any],
    exp_phase_result: dict[str, Any],
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
    comparison: dict[str, Any],
) -> None:
    """Render the Download Reports page."""
    render_page_header(
        "Download Scientific Reports",
        "Export a complete publication-style PDF report with cover page, equations, comparison tables, "
        "and high-resolution graphs, or download calculated results as CSV.",
        badge="REPORTING & EXPORT",
    )
    render_data_source_banner(data_report)

    col_pdf, col_csv = st.columns(2, gap="large")

    with col_pdf:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#38BDF8;">Full PDF Scientific Report</h4>
                <p style="color:#CBD5E1; font-size:0.9rem; line-height:1.6;">
                    Includes a styled cover page and all 15 required analytical sections:
                    project objective, dataset overview, replicate &amp; average curves, model equations,
                    estimated growth rates, carrying capacity, comparison table, scientific figures,
                    best-fitting model justification, and biological conclusion.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.spinner("Preparing PDF report..."):
            pdf_bytes = generate_pdf_report(
                df=df,
                data_report=data_report,
                exp_phase_result=exp_phase_result,
                exp_full_result=exp_full_result,
                log_result=log_result,
                comparison=comparison,
            )

        st.download_button(
            label="Download Complete PDF Report",
            data=pdf_bytes,
            file_name="BioGrowth_Lab_Scientific_Report.pdf",
            mime="application/pdf",
            type="primary",
            width='stretch',
        )
        st.caption(f"Ready to download ({len(pdf_bytes) / 1024:.1f} KB)")

    with col_csv:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#A78BFA;">Calculated Results CSV Export</h4>
                <p style="color:#CBD5E1; font-size:0.9rem; line-height:1.6;">
                    Exports the full observed dataset (Time, Repeats 1–3, Average OD600, SD),
                    all model-predicted population trajectories, and summary metadata including fitted
                    parameters, R² scores, RMSE values, and the selected best model.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        csv_bytes = generate_results_csv(
            df=df,
            exp_phase_result=exp_phase_result,
            exp_full_result=exp_full_result,
            log_result=log_result,
            comparison=comparison,
        )
        st.download_button(
            label="Download Calculated Results (CSV)",
            data=csv_bytes,
            file_name="BioGrowth_Lab_Calculated_Results.csv",
            mime="text/csv",
            width='stretch',
        )
        st.caption(f"Ready to download ({len(csv_bytes) / 1024:.1f} KB)")

    st.markdown("### Report Contents Checklist")
    checklist = [
        ("1. Project Title & 2. Objective", "Included on Cover & Section 1"),
        ("3. Dataset Overview & 4-5. Replicate / Average Curves", f"{len(df)} observations + Figure 1 + Data Table"),
        ("6. Exponential & 7. Logistic Model Equations", "N(t) = N0·exp(μt) & N(t) = K / (1 + ((K-N0)/N0)·exp(-rt))"),
        (
            "8-10. Estimated Growth Rates & Carrying Capacity",
            f"μ = {exp_phase_result.get('growth_rate', 0):.4f} h⁻¹ | r = {log_result.get('growth_rate', 0):.4f} h⁻¹ | K = {log_result.get('carrying_capacity', 0):.4f}"
            if exp_phase_result.get("success") and log_result.get("success")
            else "Dynamically populated from available fits",
        ),
        ("11-12. Model Comparison Table & Scientific Graphs", "4 embedded high-DPI scientific figures"),
        ("13-15. Best-Fitting Model, Explanation & Conclusion", f"Selected: {comparison.get('best_model', 'N/A')}"),
    ]
    st.dataframe(
        pd.DataFrame(checklist, columns=["Report Section", "Live Status"]),
        width='stretch',
        hide_index=True,
    )
