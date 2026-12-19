"""Data Upload and Dataset Management page."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.data_loader import (
    EXPECTED_COLUMNS,
    generate_sample_data,
    load_sample_data,
    load_uploaded_file,
)
from utils.ui_theme import render_data_source_banner, render_page_header


def render(df: pd.DataFrame, data_report: dict[str, Any]) -> None:
    """Render the Data Upload & Management page."""
    render_page_header(
        "Data Upload & Management",
        "Upload your own CSV or Excel bacterial growth dataset (Time, Repeat_1, Repeat_2, Repeat_3), "
        "validate data integrity, or download the simulated sample dataset.",
        badge="DATA MANAGEMENT",
    )
    render_data_source_banner(data_report)

    col_left, col_right = st.columns([1.25, 1.0], gap="large")

    with col_left:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#38BDF8;">Upload Experimental Dataset</h4>
                <p style="color:#CBD5E1; font-size:0.88rem; margin-bottom:0.4rem;">
                    Required columns: <code>Time</code>, <code>Repeat_1</code>, <code>Repeat_2</code>, <code>Repeat_3</code>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        missing_strategy = st.radio(
            "Missing value handling strategy",
            options=["drop", "interpolate"],
            format_func=lambda x: (
                "Exclude rows with missing OD600 values (Recommended)"
                if x == "drop"
                else "Linearly interpolate missing OD600 values"
            ),
            horizontal=True,
            help="Controls how missing cells are treated if your uploaded file contains gaps.",
        )

        uploaded_file = st.file_uploader(
            "Upload CSV or Excel file (.csv, .xlsx, .xls)",
            type=["csv", "xlsx", "xls"],
            help="Upload bacterial growth observations with Time and three OD600 repeat columns.",
        )

        if uploaded_file is not None:
            file_sig = f"{uploaded_file.name}:{uploaded_file.size}:{missing_strategy}"
            if st.session_state.get("last_uploaded_sig") != file_sig:
                with st.spinner("Validating and processing uploaded dataset..."):
                    parsed_df, parsed_report = load_uploaded_file(
                        uploaded_file, missing_strategy=missing_strategy
                    )
                if parsed_df is not None and parsed_report.get("valid"):
                    st.session_state["dataset_df"] = parsed_df
                    st.session_state["data_report"] = parsed_report
                    st.session_state["last_uploaded_sig"] = file_sig
                    st.success(f"Successfully loaded '{uploaded_file.name}' ({len(parsed_df)} valid rows).")
                    st.rerun()
                else:
                    for err in parsed_report.get("errors", ["Invalid dataset."]):
                        st.error(err)
                    for warn in parsed_report.get("warnings", []):
                        st.warning(warn)

    with col_right:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#A78BFA;">Sample Data &amp; Controls</h4>
                <p style="color:#CBD5E1; font-size:0.88rem;">
                    Download the built-in simulated dataset as a CSV template or restore the default demo curves at any time.
                    Simulated curves are mathematically generated and do not represent real laboratory measurements.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        sample_csv_bytes = generate_sample_data().to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Sample CSV Data",
            data=sample_csv_bytes,
            file_name="sample_growth_data.csv",
            mime="text/csv",
            width='stretch',
        )

        if not data_report.get("is_sample_data", True):
            if st.button("Restore Simulated Sample Dataset", width='stretch', type="primary"):
                sample_df, sample_report = load_sample_data()
                st.session_state["dataset_df"] = sample_df
                st.session_state["data_report"] = sample_report
                st.session_state["last_uploaded_sig"] = None
                st.success("Restored simulated sample dataset.")
                st.rerun()

        st.markdown(
            f"""
            <div class="bio-card" style="margin-top:0.9rem;">
                <div class="kpi-label">Expected CSV Schema</div>
                <div style="font-family:JetBrains Mono, monospace; font-size:0.84rem; color:#22D3EE;">
                    {", ".join(EXPECTED_COLUMNS)}
                </div>
                <p style="color:#94A3B8; font-size:0.82rem; margin-top:0.45rem; margin-bottom:0;">
                    <code>Time</code>: Observation time (hours) &nbsp;|&nbsp;
                    <code>Repeat_1..3</code>: OD600 readings
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Show any validation warnings from active dataset
    for warn in data_report.get("warnings", []):
        st.warning(warn)

    # Dataset statistics cards
    stats = data_report.get("stats", {})
    st.markdown("### Active Dataset Statistics")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Observations", f"{stats.get('n_observations', len(df))}", help="Total valid time points.")
    c2.metric("Missing Cells Handled", f"{data_report.get('missing_count', 0)}", help="Missing values detected during validation.")
    c3.metric("Initial Avg OD600", f"{stats.get('initial_od_avg', 0):.4f}", help="Mean OD600 across repeats at first time point.")
    c4.metric("Peak Avg OD600", f"{stats.get('max_od_avg', 0):.4f}", help="Maximum observed Average OD600.")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Time Range", f"{stats.get('time_min', 0):.2f} – {stats.get('time_max', 0):.2f} h")
    c6.metric("Final Avg OD600", f"{stats.get('final_od_avg', 0):.4f}")
    c7.metric("Fold Increase", f"{stats.get('od_fold_change', 1):.2f}×")
    c8.metric("Mean Replicate SD", f"{stats.get('mean_replicate_std', 0):.4f}")

    st.markdown("### Dataset Preview")
    st.dataframe(
        df.style.format(
            {
                "Time": "{:.2f}",
                "Repeat_1": "{:.4f}",
                "Repeat_2": "{:.4f}",
                "Repeat_3": "{:.4f}",
                "Average_OD600": "{:.4f}",
                "Std_OD600": "{:.4f}",
            }
        ),
        width='stretch',
        height=380,
    )
