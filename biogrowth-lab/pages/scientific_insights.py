"""Scientific Insights and Educational Biology Background page."""

from __future__ import annotations

import streamlit as st

from utils.ui_theme import render_page_header


def render() -> None:
    """Render the Scientific Insights learning page."""
    render_page_header(
        "Scientific Insights & Theoretical Foundations",
        "Understand the biological mechanisms and differential equations governing microbial population kinetics.",
        badge="SCIENTIFIC KNOWLEDGE",
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#F472B6;">1. What is Exponential Growth?</h4>
                <div class="equation-box" style="font-size:0.95rem;">N(t) = N0 × exp(μt)</div>
                <p style="color:#CBD5E1; font-size:0.93rem; line-height:1.65; margin-bottom:0;">
                    Exponential growth occurs when a bacterial population increases rapidly because resources—such as
                    carbon sources, nitrogen, and dissolved oxygen—are abundant and environmental inhibition is negligible.
                    Each binary fission cycle doubles the cell count at a constant specific growth rate <b>μ</b>, resulting
                    in an accelerating J-shaped trajectory. Because no closed culture has infinite resources, pure exponential
                    dynamics only hold during the active <b>log phase</b>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#A78BFA;">3. What is Carrying Capacity (K)?</h4>
                <p style="color:#CBD5E1; font-size:0.93rem; line-height:1.65; margin-bottom:0;">
                    <b>Carrying capacity (K)</b> represents the maximum population level (measured in OD600 or cell density)
                    that the available environment can sustainably support under the model assumptions. It reflects the
                    equilibrium point where the net population growth rate approaches zero because available nutrients and
                    space balance cellular maintenance and division.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="bio-card">
                <h4 style="margin-top:0; color:#22D3EE;">2. What is Logistic Growth?</h4>
                <div class="equation-box" style="font-size:0.95rem;">N(t) = K / (1 + ((K - N0) / N0) × exp(-rt))</div>
                <p style="color:#CBD5E1; font-size:0.93rem; line-height:1.65; margin-bottom:0;">
                    Logistic growth captures density-dependent self-regulation. Initially, when population <i>N(t)</i> is small
                    relative to <i>K</i>, growth closely resembles exponential expansion. However, growth slows progressively
                    as the population approaches its environmental carrying capacity <b>K</b>, forming a characteristic
                    sigmoidal (S-shaped) curve whose maximum growth velocity occurs at <i>N = K / 2</i>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="bio-card" style="border-color: rgba(56, 189, 248, 0.45);">
                <h4 style="margin-top:0; color:#38BDF8;">4. What Limits Bacterial Growth in a Real Culture?</h4>
                <p style="color:#F8FAFC; font-size:0.95rem; line-height:1.7; margin-bottom:0;">
                    Growth in a real bacterial culture is limited by the depletion of nutrients and oxygen, which reduces
                    the resources available for reproduction. Accumulation of metabolic waste products and changes in
                    environmental conditions, such as pH, can also slow growth and eventually limit the population.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="bio-card">
            <h4 style="margin-top:0; color:#38BDF8;">Classic Microbial Batch Culture Phases</h4>
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.9rem; margin-top: 0.6rem;">
                <div style="background: rgba(11,16,32,0.55); padding: 0.85rem; border-radius: 12px; border: 1px solid rgba(56,189,248,0.18);">
                    <b style="color:#38BDF8;">Phase I — Lag Phase</b>
                    <p style="color:#94A3B8; font-size:0.86rem; margin:0.35rem 0 0 0;">
                        Cells adapt metabolically to fresh media and synthesize enzymes before rapid division begins.
                    </p>
                </div>
                <div style="background: rgba(11,16,32,0.55); padding: 0.85rem; border-radius: 12px; border: 1px solid rgba(244,114,182,0.25);">
                    <b style="color:#F472B6;">Phase II — Exponential (Log) Phase</b>
                    <p style="color:#94A3B8; font-size:0.86rem; margin:0.35rem 0 0 0;">
                        Balanced, rapid doubling at constant specific growth rate μ while nutrients remain abundant.
                    </p>
                </div>
                <div style="background: rgba(11,16,32,0.55); padding: 0.85rem; border-radius: 12px; border: 1px solid rgba(34,211,238,0.25);">
                    <b style="color:#22D3EE;">Phase III — Deceleration &amp; Stationary</b>
                    <p style="color:#94A3B8; font-size:0.86rem; margin:0.35rem 0 0 0;">
                        Resource exhaustion and waste buildup slow division until growth plateaus near carrying capacity K.
                    </p>
                </div>
                <div style="background: rgba(11,16,32,0.55); padding: 0.85rem; border-radius: 12px; border: 1px solid rgba(167,139,250,0.25);">
                    <b style="color:#A78BFA;">Phase IV — Death Phase (Extended)</b>
                    <p style="color:#94A3B8; font-size:0.86rem; margin:0.35rem 0 0 0;">
                        Prolonged starvation or toxicity causes viable cell decline beyond the scope of simple logistic equilibrium.
                    </p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
