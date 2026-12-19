"""About Project page for BioGrowth Lab."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from utils.ui_theme import render_page_header


def render() -> None:
    """Render the About Project page."""
    render_page_header(
        "About BioGrowth Lab",
        "Project identity, scientific scope, architecture, and computational stack.",
        badge="PROJECT INFORMATION",
    )

    col_logo, col_meta = st.columns([0.85, 1.65], gap="large")
    with col_logo:
        logo_path = Path(__file__).resolve().parent.parent / "assets" / "logo.png"
        if logo_path.exists():
            st.image(str(logo_path), width='stretch')
        else:
            st.markdown(
                """
                <div class="bio-card" style="text-align:center; padding: 2.2rem 1rem;">
                    <h2 style="margin:0; color:#38BDF8;">BIOGROWTH LAB</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_meta:
        st.markdown(
            """
            <div class="bio-card">
                <h3 style="margin-top:0; color:#38BDF8;">Project Specifications</h3>
                <table style="width:100%; border-collapse:collapse; color:#E2E8F0; font-size:0.95rem;">
                    <tr style="border-bottom:1px solid rgba(148,163,184,0.16);">
                        <td style="padding:0.6rem 0.4rem; color:#94A3B8; width:34%;"><b>Project Name</b></td>
                        <td style="padding:0.6rem 0.4rem;">BioGrowth Lab</td>
                    </tr>
                    <tr style="border-bottom:1px solid rgba(148,163,184,0.16);">
                        <td style="padding:0.6rem 0.4rem; color:#94A3B8;"><b>Project Domain</b></td>
                        <td style="padding:0.6rem 0.4rem;">Computational Biology and Data Science</td>
                    </tr>
                    <tr style="border-bottom:1px solid rgba(148,163,184,0.16);">
                        <td style="padding:0.6rem 0.4rem; color:#94A3B8;"><b>Project Type</b></td>
                        <td style="padding:0.6rem 0.4rem;">Scientific Modelling and Data Visualization</td>
                    </tr>
                    <tr style="border-bottom:1px solid rgba(148,163,184,0.16);">
                        <td style="padding:0.6rem 0.4rem; color:#94A3B8;"><b>Objective</b></td>
                        <td style="padding:0.6rem 0.4rem;">To analyse bacterial population growth using exponential and logistic mathematical models.</td>
                    </tr>
                    <tr>
                        <td style="padding:0.6rem 0.4rem; color:#94A3B8;"><b>Technologies</b></td>
                        <td style="padding:0.6rem 0.4rem;">Python, Streamlit, NumPy, Pandas, SciPy, Plotly and Matplotlib</td>
                    </tr>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="bio-card">
            <h4 style="margin-top:0; color:#A78BFA;">Modular Architecture</h4>
            <p style="color:#CBD5E1; font-size:0.92rem; line-height:1.65; margin-bottom:0;">
                BioGrowth Lab is engineered with clean separation of concerns across <code>models/</code>
                (exponential and logistic parameter estimation via <code>scipy.optimize.curve_fit</code>),
                <code>utils/</code> (data validation, scikit-learn evaluation metrics, Plotly/Matplotlib visualization,
                and ReportLab PDF generation), and <code>pages/</code> (10 interactive analytical workflows).
                Built for academic demonstration and computational biology research.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
