"""Premium glassmorphism dark-navy scientific UI styling and reusable components."""

from __future__ import annotations

import streamlit as st


def inject_custom_css() -> None:
    """Inject global CSS theme matching #0B1020, #38BDF8, #8B5CF6, and glassmorphism."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

        :root {
            --bg-navy: #0B1020;
            --bg-surface: rgba(17, 24, 48, 0.72);
            --electric-blue: #38BDF8;
            --purple-accent: #8B5CF6;
            --cyan-accent: #22D3EE;
            --text-primary: #F8FAFC;
            --text-muted: #94A3B8;
            --border-glass: rgba(56, 189, 248, 0.22);
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            color: var(--text-primary);
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 10%, rgba(56, 189, 248, 0.14) 0%, transparent 38%),
                radial-gradient(circle at 88% 15%, rgba(139, 92, 246, 0.16) 0%, transparent 42%),
                radial-gradient(circle at 50% 90%, rgba(34, 211, 238, 0.08) 0%, transparent 45%),
                #0B1020;
            background-attachment: fixed;
        }

        /* Hide default Streamlit multipage nav just in case */
        [data-testid="stSidebarNav"] {
            display: none !important;
        }

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(11, 16, 32, 0.96) 0%, rgba(15, 23, 46, 0.97) 100%);
            border-right: 1px solid rgba(56, 189, 248, 0.18);
        }

        section[data-testid="stSidebar"] .stButton > button {
            width: 100%;
            text-align: left;
            justify-content: flex-start;
            background: rgba(17, 24, 48, 0.55);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 12px;
            color: #CBD5E1;
            padding: 0.56rem 0.9rem;
            font-weight: 500;
            transition: all 0.22s ease;
        }

        section[data-testid="stSidebar"] .stButton > button:hover {
            background: linear-gradient(90deg, rgba(56, 189, 248, 0.18), rgba(139, 92, 246, 0.18));
            border-color: rgba(56, 189, 248, 0.5);
            color: #FFFFFF;
            transform: translateX(3px);
        }

        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, rgba(56, 189, 248, 0.28), rgba(139, 92, 246, 0.32));
            border: 1px solid #38BDF8;
            color: #FFFFFF;
            font-weight: 700;
            box-shadow: 0 4px 18px rgba(56, 189, 248, 0.2);
        }

        /* Main container padding */
        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 3rem;
            max-width: 1320px;
        }

        /* Glassmorphism Cards */
        .bio-card {
            background: rgba(17, 24, 48, 0.65);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(56, 189, 248, 0.20);
            border-radius: 18px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
            transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
            margin-bottom: 1rem;
        }

        .bio-card:hover {
            transform: translateY(-3px);
            border-color: rgba(56, 189, 248, 0.48);
            box-shadow: 0 14px 36px rgba(56, 189, 248, 0.14);
        }

        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            margin: 1rem 0 1.4rem 0;
        }

        @media (max-width: 980px) {
            .kpi-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        @media (max-width: 640px) {
            .kpi-grid {
                grid-template-columns: 1fr;
            }
        }

        .kpi-card {
            background: linear-gradient(145deg, rgba(17, 24, 48, 0.82), rgba(22, 31, 62, 0.68));
            backdrop-filter: blur(14px);
            border: 1px solid rgba(56, 189, 248, 0.24);
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            position: relative;
            overflow: hidden;
            transition: all 0.25s ease;
        }

        .kpi-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #38BDF8, #8B5CF6, #22D3EE);
        }

        .kpi-card:hover {
            transform: translateY(-3px);
            border-color: rgba(139, 92, 246, 0.55);
            box-shadow: 0 12px 28px rgba(56, 189, 248, 0.16);
        }

        .kpi-label {
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #94A3B8;
            font-weight: 600;
            margin-bottom: 0.45rem;
        }

        .kpi-value {
            font-size: 1.65rem;
            font-weight: 800;
            color: #F8FAFC;
            line-height: 1.2;
            margin-bottom: 0.25rem;
        }

        .kpi-sub {
            font-size: 0.82rem;
            color: #38BDF8;
            font-weight: 500;
        }

        /* Hero Section */
        .hero-banner {
            background: linear-gradient(135deg, rgba(15, 23, 46, 0.92) 0%, rgba(28, 25, 68, 0.86) 55%, rgba(14, 34, 58, 0.90) 100%);
            border: 1px solid rgba(56, 189, 248, 0.34);
            border-radius: 22px;
            padding: 1.8rem 2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 18px 46px rgba(2, 6, 23, 0.55);
            display: grid;
            grid-template-columns: 1.35fr 1fr;
            gap: 1.5rem;
            align-items: center;
            position: relative;
            overflow: hidden;
        }

        @media (max-width: 860px) {
            .hero-banner {
                grid-template-columns: 1fr;
                padding: 1.35rem 1.25rem;
            }
        }

        .hero-badge {
            display: inline-block;
            padding: 0.28rem 0.78rem;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.42);
            color: #38BDF8;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.75rem;
        }

        .hero-title {
            font-size: clamp(1.65rem, 3vw, 2.35rem);
            font-weight: 800;
            line-height: 1.15;
            margin: 0 0 0.65rem 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #38BDF8 55%, #A78BFA 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-desc {
            color: #CBD5E1;
            font-size: 0.96rem;
            line-height: 1.6;
            margin: 0;
        }

        .equation-box {
            background: rgba(11, 16, 32, 0.78);
            border: 1px solid rgba(139, 92, 246, 0.4);
            border-radius: 14px;
            padding: 0.9rem 1.2rem;
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.05rem;
            color: #22D3EE;
            margin: 0.6rem 0 1rem 0;
        }

        .status-pill-sim {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            background: rgba(139, 92, 246, 0.18);
            border: 1px solid rgba(167, 139, 250, 0.45);
            color: #DDD6FE;
            border-radius: 999px;
            padding: 0.25rem 0.75rem;
            font-size: 0.78rem;
            font-weight: 600;
        }

        .status-pill-user {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            background: rgba(34, 211, 238, 0.15);
            border: 1px solid rgba(34, 211, 238, 0.48);
            color: #A5F3FC;
            border-radius: 999px;
            padding: 0.25rem 0.75rem;
            font-size: 0.78rem;
            font-weight: 600;
        }

        /* Animated SVG curve keyframes */
        @keyframes drawCurve {
            0% { stroke-dashoffset: 420; }
            100% { stroke-dashoffset: 0; }
        }
        @keyframes pulseNode {
            0%, 100% { opacity: 0.55; r: 3.5; }
            50% { opacity: 1; r: 5.5; }
        }
        .anim-curve {
            stroke-dasharray: 420;
            stroke-dashoffset: 420;
            animation: drawCurve 2.6s ease-out forwards;
        }
        .anim-node {
            animation: pulseNode 2.4s ease-in-out infinite;
        }

        /* Buttons & Download buttons */
        .stDownloadButton > button, .stButton > button {
            border-radius: 12px;
            transition: all 0.2s ease;
        }

        /* Tables */
        [data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(56, 189, 248, 0.2);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str, badge: str = "BIOGROWTH LAB") -> None:
    """Render a consistent glassmorphic page header."""
    st.markdown(
        f"""
        <div class="bio-card" style="padding: 1.25rem 1.5rem; background: linear-gradient(120deg, rgba(17,24,48,0.88), rgba(30,27,75,0.72));">
            <span class="hero-badge" style="margin-bottom: 0.45rem;">{badge}</span>
            <h2 style="margin: 0.1rem 0 0.35rem 0; font-weight: 800; color: #F8FAFC;">{title}</h2>
            <p style="margin: 0; color: #CBD5E1; font-size: 0.94rem;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_data_source_banner(data_report: dict) -> None:
    """Clearly label whether active data is simulated sample data or user-uploaded data."""
    is_sample = bool(data_report.get("is_sample_data", True))
    source_name = data_report.get("source_name", "Dataset")
    if is_sample:
        st.markdown(
            """
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.6rem;
                        background: rgba(139, 92, 246, 0.12); border: 1px solid rgba(167, 139, 250, 0.38);
                        border-radius: 12px; padding: 0.65rem 1rem; margin-bottom: 1rem;">
                <div>
                    <span class="status-pill-sim">SIMULATED SAMPLE DATA</span>
                    <span style="color:#E2E8F0; font-size:0.88rem; margin-left:0.6rem;">
                        Currently displaying auto-generated simulated bacterial growth curves — <b>not actual laboratory measurements</b>.
                    </span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.6rem;
                        background: rgba(34, 211, 238, 0.10); border: 1px solid rgba(34, 211, 238, 0.38);
                        border-radius: 12px; padding: 0.65rem 1rem; margin-bottom: 1rem;">
                <div>
                    <span class="status-pill-user">USER DATASET ACTIVE</span>
                    <span style="color:#E2E8F0; font-size:0.88rem; margin-left:0.6rem;">
                        Active source: <b>{source_name}</b>
                    </span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_animated_hero() -> None:
    """Render the animated scientific hero section for Home Dashboard."""
    st.markdown(
        """
        <div class="hero-banner">
            <div>
                <div class="hero-badge">Computational Biology • Modelling Population Growth</div>
                <h1 class="hero-title">BIOGROWTH LAB</h1>
                <p class="hero-desc">
                    Interactive Bacterial Population Growth Modelling &amp; Prediction Platform.
                    Fit <b>Exponential</b> and <b>Logistic</b> differential growth models to OD600 experimental
                    replicates, estimate intrinsic growth rates and carrying capacity, compare goodness-of-fit
                    rigorously, and export publication-ready scientific reports.
                </p>
            </div>
            <div style="background: rgba(11, 16, 32, 0.62); border: 1px solid rgba(56,189,248,0.28); border-radius: 16px; padding: 0.85rem;">
                <svg viewBox="0 0 340 165" width="100%" height="165" xmlns="http://www.w3.org/2000/svg">
                    <defs>
                        <linearGradient id="logGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#38BDF8"/>
                            <stop offset="50%" stop-color="#22D3EE"/>
                            <stop offset="100%" stop-color="#8B5CF6"/>
                        </linearGradient>
                        <linearGradient id="fillGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="rgba(56,189,248,0.28)"/>
                            <stop offset="100%" stop-color="rgba(11,16,32,0.0)"/>
                        </linearGradient>
                    </defs>
                    <!-- Grid lines -->
                    <line x1="28" y1="25" x2="322" y2="25" stroke="rgba(148,163,184,0.16)" stroke-dasharray="3,3"/>
                    <line x1="28" y1="60" x2="322" y2="60" stroke="rgba(148,163,184,0.14)" stroke-dasharray="3,3"/>
                    <line x1="28" y1="95" x2="322" y2="95" stroke="rgba(148,163,184,0.14)" stroke-dasharray="3,3"/>
                    <line x1="28" y1="135" x2="322" y2="135" stroke="rgba(148,163,184,0.32)"/>
                    <line x1="28" y1="18" x2="28" y2="135" stroke="rgba(148,163,184,0.32)"/>
                    <!-- Carrying capacity line -->
                    <line x1="28" y1="30" x2="322" y2="30" stroke="#A855F7" stroke-width="1.2" stroke-dasharray="5,4" opacity="0.8"/>
                    <text x="235" y="23" fill="#C4B5FD" font-size="9" font-family="Inter, sans-serif">Carrying Capacity (K)</text>
                    <!-- Area under logistic curve -->
                    <path d="M 28 130 C 90 128, 125 110, 165 78 C 205 46, 240 32, 320 31 L 320 135 L 28 135 Z" fill="url(#fillGrad)"/>
                    <!-- Exponential divergence dashed curve -->
                    <path d="M 28 130 C 85 126, 130 98, 175 20" fill="none" stroke="#F472B6" stroke-width="1.8" stroke-dasharray="4,4" opacity="0.85"/>
                    <!-- Logistic sigmoidal animated curve -->
                    <path class="anim-curve" d="M 28 130 C 90 128, 125 110, 165 78 C 205 46, 240 32, 320 31" fill="none" stroke="url(#logGrad)" stroke-width="3.2" stroke-linecap="round"/>
                    <!-- Pulsing data points -->
                    <circle class="anim-node" cx="48" cy="129" r="3.5" fill="#38BDF8"/>
                    <circle class="anim-node" cx="95" cy="122" r="3.5" fill="#38BDF8"/>
                    <circle class="anim-node" cx="140" cy="98" r="3.5" fill="#22D3EE"/>
                    <circle class="anim-node" cx="180" cy="65" r="3.5" fill="#22D3EE"/>
                    <circle class="anim-node" cx="225" cy="40" r="3.5" fill="#8B5CF6"/>
                    <circle class="anim-node" cx="285" cy="32" r="3.5" fill="#8B5CF6"/>
                    <text x="150" y="152" fill="#94A3B8" font-size="9" font-family="Inter, sans-serif">Culture Time (t)</text>
                </svg>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
