"""BIOGROWTH LAB – Bacterial Population Growth Modelling & Prediction Platform."""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

from models.exponential import fit_exponential_model
from models.logistic import fit_logistic_model
from pages import (
    about,
    dashboard,
    data_upload,
    exponential_model,
    growth_analysis,
    logistic_model,
    model_comparison,
    prediction,
    reports,
    scientific_insights,
)
from utils.data_loader import load_sample_data
from utils.model_evaluation import compare_models
from utils.ui_theme import inject_custom_css

LOGO_PATH = BASE_DIR / "assets" / "logo.png"

st.set_page_config(
    page_title="BIOGROWTH LAB – Bacterial Population Growth Modelling",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_ITEMS = [
    ("Home Dashboard", "📊"),
    ("Data Upload", "📁"),
    ("Growth Curve Analysis", "📈"),
    ("Exponential Model", "📐"),
    ("Logistic Model", "🔬"),
    ("Model Comparison", "⚖️"),
    ("Growth Prediction", "🧪"),
    ("Scientific Insights", "📚"),
    ("Download Reports", "📄"),
    ("About Project", "ℹ️"),
]


def _ensure_dataset_loaded() -> None:
    if "dataset_df" not in st.session_state or "data_report" not in st.session_state:
        with st.spinner("Initializing BioGrowth Lab simulated sample dataset..."):
            df, report = load_sample_data()
        st.session_state["dataset_df"] = df
        st.session_state["data_report"] = report


def _run_model_pipeline(df) -> tuple[dict, dict, dict, dict]:
    t_vals = df["Time"].to_numpy()
    y_vals = df["Average_OD600"].to_numpy()
    with st.spinner("Fitting Exponential and Logistic growth models..."):
        exp_phase_result = fit_exponential_model(t_vals, y_vals, growth_phase_only=True)
        exp_full_result = fit_exponential_model(t_vals, y_vals, growth_phase_only=False)
        log_result = fit_logistic_model(t_vals, y_vals)
        comparison = compare_models(exp_full_result, log_result)
    return exp_phase_result, exp_full_result, log_result, comparison


def main() -> None:
    inject_custom_css()
    _ensure_dataset_loaded()

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Home Dashboard"

    df = st.session_state["dataset_df"]
    data_report = st.session_state["data_report"]

    # Sidebar Navigation
    with st.sidebar:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width='stretch')
        else:
            st.markdown(
                "<h2 style='color:#38BDF8; margin-bottom:0;'>BIOGROWTH LAB</h2>",
                unsafe_allow_html=True,
            )

        st.markdown(
            "<p style='color:#94A3B8; font-size:0.78rem; margin-top:-0.4rem; margin-bottom:0.9rem;'>"
            "Bacterial Growth Modelling &amp; Prediction</p>",
            unsafe_allow_html=True,
        )

        active_page = st.session_state["current_page"]
        for page_name, icon in NAV_ITEMS:
            btn_type = "primary" if active_page == page_name else "secondary"
            if st.button(f"{icon}  {page_name}", key=f"nav_{page_name}", type=btn_type, width='stretch'):
                st.session_state["current_page"] = page_name
                st.rerun()

        st.markdown("---")
        is_sample = bool(data_report.get("is_sample_data", True))
        badge_label = "Simulated Sample Data" if is_sample else "Uploaded Dataset"
        badge_color = "#A78BFA" if is_sample else "#22D3EE"
        st.markdown(
            f"""
            <div style="background: rgba(17,24,48,0.75); border: 1px solid rgba(56,189,248,0.2);
                        border-radius: 12px; padding: 0.7rem 0.85rem; font-size: 0.8rem;">
                <div style="color:#94A3B8; text-transform:uppercase; font-size:0.7rem; letter-spacing:0.06em;">
                    Active Dataset
                </div>
                <div style="color:{badge_color}; font-weight:700; margin-top:0.2rem;">
                    {badge_label}
                </div>
                <div style="color:#CBD5E1; margin-top:0.2rem;">
                    {len(df)} observations &bull; {df['Time'].min():.1f}–{df['Time'].max():.1f} h
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Dynamic model fitting on active dataset
    exp_phase_result, exp_full_result, log_result, comparison = _run_model_pipeline(df)

    page = st.session_state["current_page"]
    if page == "Home Dashboard":
        dashboard.render(df, data_report, exp_phase_result, exp_full_result, log_result, comparison)
    elif page == "Data Upload":
        data_upload.render(df, data_report)
    elif page == "Growth Curve Analysis":
        growth_analysis.render(df, data_report)
    elif page == "Exponential Model":
        exponential_model.render(df, data_report, exp_phase_result)
    elif page == "Logistic Model":
        logistic_model.render(df, data_report, log_result)
    elif page == "Model Comparison":
        model_comparison.render(df, data_report, exp_full_result, log_result, comparison)
    elif page == "Growth Prediction":
        prediction.render(df, exp_phase_result, log_result)
    elif page == "Scientific Insights":
        scientific_insights.render()
    elif page == "Download Reports":
        reports.render(df, data_report, exp_phase_result, exp_full_result, log_result, comparison)
    elif page == "About Project":
        about.render()


if __name__ == "__main__":
    main()
