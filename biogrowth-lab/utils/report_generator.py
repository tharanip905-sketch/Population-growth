"""Professional PDF and CSV report generation using ReportLab."""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from utils.visualizations import (
    render_comparison_png,
    render_exponential_fit_png,
    render_growth_curves_png,
    render_logistic_fit_png,
)

NAVY = colors.HexColor("#0B1020")
SLATE_DARK = colors.HexColor("#111830")
BLUE = colors.HexColor("#0284C7")
ELECTRIC_BLUE = colors.HexColor("#38BDF8")
PURPLE = colors.HexColor("#7C3AED")
TEXT_DARK = colors.HexColor("#0F172A")
TEXT_MUTED = colors.HexColor("#475569")
BORDER_LIGHT = colors.HexColor("#CBD5E1")
BG_LIGHT = colors.HexColor("#F1F5F9")


def _build_cover_canvas(canvas_obj, doc, is_sample: bool, source_name: str):
    """Draw a sleek dark-navy scientific cover page background on page 1."""
    canvas_obj.saveState()
    w, h = A4
    # Deep navy backdrop
    canvas_obj.setFillColor(NAVY)
    canvas_obj.rect(0, 0, w, h, fill=1, stroke=0)

    # Top electric blue & purple accent bars
    canvas_obj.setFillColor(PURPLE)
    canvas_obj.rect(0, h - 18, w, 18, fill=1, stroke=0)
    canvas_obj.setFillColor(ELECTRIC_BLUE)
    canvas_obj.rect(0, h - 24, w * 0.65, 6, fill=1, stroke=0)

    # Subtle decorative geometric circle accents
    canvas_obj.setStrokeColor(colors.HexColor("#1E293B"))
    canvas_obj.setLineWidth(1.5)
    canvas_obj.circle(w - 60, 120, 140, stroke=1, fill=0)
    canvas_obj.circle(w - 60, 120, 95, stroke=1, fill=0)

    # Footer bar on cover
    canvas_obj.setFillColor(SLATE_DARK)
    canvas_obj.rect(0, 0, w, 68, fill=1, stroke=0)
    canvas_obj.setFillColor(colors.HexColor("#94A3B8"))
    canvas_obj.setFont("Helvetica", 9)
    data_label = "Simulated Sample Data (Demo)" if is_sample else f"Uploaded Dataset: {source_name}"
    canvas_obj.drawString(50, 38, f"BIOGROWTH LAB  |  Computational Biology & Scientific Modelling  |  {data_label}")
    canvas_obj.drawString(50, 22, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    canvas_obj.restoreState()


def _build_later_canvas(canvas_obj, doc):
    """Draw subtle header and page number on report body pages."""
    canvas_obj.saveState()
    w, h = A4
    canvas_obj.setStrokeColor(BORDER_LIGHT)
    canvas_obj.setLineWidth(0.6)
    canvas_obj.line(45, h - 38, w - 45, h - 38)
    canvas_obj.setFont("Helvetica-Bold", 8.5)
    canvas_obj.setFillColor(BLUE)
    canvas_obj.drawString(45, h - 30, "BIOGROWTH LAB  —  Bacterial Population Growth Analysis Report")
    canvas_obj.setFont("Helvetica", 8.5)
    canvas_obj.setFillColor(TEXT_MUTED)
    canvas_obj.drawRightString(w - 45, 25, f"Page {doc.page}")
    canvas_obj.restoreState()


def generate_pdf_report(
    df: pd.DataFrame,
    data_report: dict[str, Any],
    exp_phase_result: dict[str, Any],
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
    comparison: dict[str, Any],
) -> bytes:
    """Generate a comprehensive multi-page PDF scientific report with ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=48,
        rightMargin=48,
        topMargin=52,
        bottomMargin=44,
        title="BioGrowth Lab - Bacterial Population Growth Report",
        author="BioGrowth Lab",
    )

    styles = getSampleStyleSheet()
    cover_kicker = ParagraphStyle(
        "CoverKicker",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        textColor=ELECTRIC_BLUE,
        spaceAfter=12,
    )
    cover_title = ParagraphStyle(
        "CoverTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=34,
        textColor=colors.white,
        alignment=0,
        spaceAfter=14,
    )
    cover_sub = ParagraphStyle(
        "CoverSub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=13,
        leading=19,
        textColor=colors.HexColor("#CBD5E1"),
        spaceAfter=28,
    )
    cover_box = ParagraphStyle(
        "CoverBox",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=16,
        textColor=colors.HexColor("#E2E8F0"),
    )

    h1 = ParagraphStyle(
        "SectionH1",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=NAVY,
        spaceBefore=14,
        spaceAfter=6,
    )
    h2 = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=BLUE,
        spaceBefore=10,
        spaceAfter=4,
    )
    body = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14.5,
        textColor=TEXT_DARK,
        spaceAfter=6,
    )
    eq_style = ParagraphStyle(
        "EquationStyle",
        parent=styles["Normal"],
        fontName="Courier-Bold",
        fontSize=10.5,
        leading=14,
        textColor=PURPLE,
        backColor=BG_LIGHT,
        borderPadding=6,
        spaceAfter=8,
    )

    is_sample = bool(data_report.get("is_sample_data", True))
    source_name = str(data_report.get("source_name", "Dataset"))
    stats = data_report.get("stats", {})

    story = []

    # --- COVER PAGE ---
    story.append(Spacer(1, 1.0 * inch))
    story.append(Paragraph("SCIENTIFIC MODELLING & ANALYTICAL REPORT", cover_kicker))
    story.append(Paragraph("BIOGROWTH LAB<br/>Bacterial Population Growth<br/>Modelling &amp; Prediction", cover_title))
    story.append(
        Paragraph(
            "Comparative curve-fitting analysis of bacterial optical density (OD600) kinetics using "
            "Exponential and Logistic differential population models.",
            cover_sub,
        )
    )

    best_model_name = comparison.get("best_model", "N/A")
    best_r2 = comparison.get("best_r2", float("nan"))
    best_r2_str = f"{best_r2:.4f}" if pd.notna(best_r2) else "N/A"
    k_val = log_result.get("carrying_capacity")
    k_str = f"{k_val:.4f} OD600" if log_result.get("success") and k_val is not None else "N/A"

    cover_summary_data = [
        [Paragraph("<b>Dataset Source</b>", cover_box), Paragraph(source_name, cover_box)],
        [Paragraph("<b>Data Classification</b>", cover_box), Paragraph("Simulated Sample Data (Non-Lab)" if is_sample else "User-Uploaded Experimental Dataset", cover_box)],
        [Paragraph("<b>Observations</b>", cover_box), Paragraph(f"{stats.get('n_observations', len(df))} time points ({stats.get('time_min', 0):.2f} – {stats.get('time_max', 0):.2f} h)", cover_box)],
        [Paragraph("<b>Best-Fitting Model</b>", cover_box), Paragraph(f"{best_model_name} (R² = {best_r2_str})", cover_box)],
        [Paragraph("<b>Estimated Carrying Capacity (K)</b>", cover_box), Paragraph(k_str, cover_box)],
        [Paragraph("<b>Assignment Reference</b>", cover_box), Paragraph("Modelling Population Growth", cover_box)],
    ]
    cover_table = Table(cover_summary_data, colWidths=[2.3 * inch, 4.1 * inch])
    cover_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SLATE_DARK),
                ("BOX", (0, 0), (-1, -1), 1.0, ELECTRIC_BLUE),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#334155")),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(cover_table)
    story.append(PageBreak())

    # --- SECTION 1 & 2: TITLE & OBJECTIVE ---
    story.append(Paragraph("1. Project Title &amp; Objective", h1))
    story.append(Paragraph("<b>Project Title:</b> BioGrowth Lab – Bacterial Population Growth Modelling &amp; Prediction Platform", body))
    story.append(
        Paragraph(
            "<b>Project Objective:</b> To analyse bacterial population growth trajectories measured via optical density (OD600), "
            "fit both the Exponential Growth Model and Logistic Growth Model using non-linear least-squares optimization "
            "(scipy.optimize.curve_fit), estimate growth rates and carrying capacity, visualize experimental replicates "
            "alongside the average growth curve, and objectively determine which mathematical model provides the superior fit.",
            body,
        )
    )

    # --- SECTION 3: DATASET OVERVIEW ---
    story.append(Paragraph("2. Dataset Overview", h1))
    notice = (
        "Note: The active dataset is mathematically simulated sample data generated for demonstration, not actual laboratory measurements."
        if is_sample
        else f"Active dataset loaded from user file: {source_name}."
    )
    story.append(Paragraph(notice, body))

    overview_rows = [
        ["Metric", "Value", "Metric", "Value"],
        ["Total Observations", str(stats.get("n_observations", len(df))), "Time Range", f"{stats.get('time_min', 0):.2f} – {stats.get('time_max', 0):.2f} h"],
        ["Initial Avg OD600", f"{stats.get('initial_od_avg', 0):.4f}", "Final Avg OD600", f"{stats.get('final_od_avg', 0):.4f}"],
        ["Peak Avg OD600", f"{stats.get('max_od_avg', 0):.4f}", "Mean Replicate SD", f"{stats.get('mean_replicate_std', 0):.4f}"],
    ]
    overview_tbl = Table(overview_rows, colWidths=[1.6 * inch, 1.6 * inch, 1.6 * inch, 1.6 * inch])
    overview_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, -1), BG_LIGHT),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(overview_tbl)
    story.append(Spacer(1, 8))

    # --- SECTION 4 & 5: THREE REPEAT CURVES & AVERAGE CURVE ---
    story.append(Paragraph("3. Experimental Repeats &amp; Average Growth Curve", h1))
    story.append(
        Paragraph(
            "The three experimental repeats (Repeat_1, Repeat_2, Repeat_3) and their computed row-wise mean "
            "(Average_OD600) are plotted below alongside a ±1 standard deviation envelope.",
            body,
        )
    )
    curves_png = render_growth_curves_png(df)
    story.append(RLImage(io.BytesIO(curves_png), width=6.4 * inch, height=3.45 * inch))
    story.append(Spacer(1, 6))

    # Compact data sample table (all rows if <= 28, otherwise every 2nd + last)
    preview_df = df if len(df) <= 28 else df.iloc[::2].copy()
    data_table_rows = [["Time (h)", "Repeat 1", "Repeat 2", "Repeat 3", "Average OD600"]]
    for _, row in preview_df.iterrows():
        data_table_rows.append(
            [
                f"{row['Time']:.2f}",
                f"{row['Repeat_1']:.4f}",
                f"{row['Repeat_2']:.4f}",
                f"{row['Repeat_3']:.4f}",
                f"{row['Average_OD600']:.4f}",
            ]
        )
    obs_tbl = Table(data_table_rows, colWidths=[1.1 * inch, 1.3 * inch, 1.3 * inch, 1.3 * inch, 1.4 * inch])
    obs_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), SLATE_DARK),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER_LIGHT),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
            ]
        )
    )
    story.append(obs_tbl)
    story.append(PageBreak())

    # --- SECTION 6-10: MATHEMATICAL MODELS & PARAMETERS ---
    story.append(Paragraph("4. Mathematical Models &amp; Parameter Estimates", h1))

    story.append(Paragraph("4.1 Exponential Growth Model", h2))
    story.append(Paragraph("N(t) = N0 × exp(μt)", eq_style))
    if exp_phase_result.get("success"):
        exp_mu = exp_phase_result["growth_rate"]
        exp_n0 = exp_phase_result["n0"]
        exp_r2 = exp_phase_result["r2"]
        exp_rmse = exp_phase_result["rmse"]
        story.append(
            Paragraph(
                f"Fitted primarily to the active growth phase (t = {exp_phase_result['fit_start_time']:.2f} to "
                f"{exp_phase_result['fit_end_time']:.2f} h): <b>Initial Population (N0)</b> = {exp_n0:.4f} OD600, "
                f"<b>Exponential Growth Rate (μ)</b> = {exp_mu:.4f} h<super>-1</super>, "
                f"<b>Growth-Phase R²</b> = {exp_r2:.4f}, <b>RMSE</b> = {exp_rmse:.4f}. "
                "Unlimited exponential growth is biologically unrealistic over the entire culture period because "
                "nutrient depletion and metabolic waste eventually constrain division.",
                body,
            )
        )
        exp_png = render_exponential_fit_png(exp_phase_result)
        story.append(RLImage(io.BytesIO(exp_png), width=6.2 * inch, height=3.3 * inch))
    else:
        story.append(Paragraph(f"Exponential fitting warning: {exp_phase_result.get('error', 'Failed')}", body))

    story.append(Paragraph("4.2 Logistic Growth Model", h2))
    story.append(Paragraph("N(t) = K / (1 + ((K - N0) / N0) × exp(-rt))", eq_style))
    if log_result.get("success"):
        story.append(
            Paragraph(
                f"Fitted across the complete culture trajectory: <b>Initial Population (N0)</b> = {log_result['n0']:.4f} OD600, "
                f"<b>Logistic Growth Rate (r)</b> = {log_result['growth_rate']:.4f} h<super>-1</super>, "
                f"<b>Carrying Capacity (K)</b> = {log_result['carrying_capacity']:.4f} OD600, "
                f"<b>R²</b> = {log_result['r2']:.4f}, <b>RMSE</b> = {log_result['rmse']:.4f}.",
                body,
            )
        )
        log_png = render_logistic_fit_png(log_result)
        story.append(RLImage(io.BytesIO(log_png), width=6.2 * inch, height=3.3 * inch))
    else:
        story.append(Paragraph(f"Logistic fitting warning: {log_result.get('error', 'Failed')}", body))

    story.append(PageBreak())

    # --- SECTION 11-15: MODEL COMPARISON, BEST MODEL, EXPLANATION & CONCLUSION ---
    story.append(Paragraph("5. Model Comparison &amp; Selection", h1))

    exp_full_mu = f"{exp_full_result['growth_rate']:.4f} h⁻¹" if exp_full_result.get("success") else "Failed"
    exp_full_r2 = f"{exp_full_result['full_r2']:.4f}" if exp_full_result.get("success") else "N/A"
    exp_full_rmse = f"{exp_full_result['full_rmse']:.4f}" if exp_full_result.get("success") else "N/A"

    log_r = f"{log_result['growth_rate']:.4f} h⁻¹" if log_result.get("success") else "Failed"
    log_k = f"{log_result['carrying_capacity']:.4f} OD600" if log_result.get("success") else "N/A"
    log_r2 = f"{log_result['r2']:.4f}" if log_result.get("success") else "N/A"
    log_rmse = f"{log_result['rmse']:.4f}" if log_result.get("success") else "N/A"

    comp_rows = [
        ["Metric", "Exponential (Full Curve)", "Logistic (Full Curve)"],
        ["Growth rate", exp_full_mu, log_r],
        ["Carrying capacity (K)", "Not applicable", log_k],
        ["R² score", exp_full_r2, log_r2],
        ["RMSE", exp_full_rmse, log_rmse],
    ]
    comp_tbl = Table(comp_rows, colWidths=[2.2 * inch, 2.1 * inch, 2.1 * inch])
    comp_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.6, BORDER_LIGHT),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(comp_tbl)
    story.append(Spacer(1, 10))

    comp_png = render_comparison_png(
        df["Time"].to_numpy(),
        df["Average_OD600"].to_numpy(),
        exp_full_result,
        log_result,
    )
    story.append(RLImage(io.BytesIO(comp_png), width=6.3 * inch, height=3.4 * inch))
    story.append(Spacer(1, 10))

    story.append(Paragraph("6. Best-Fitting Model &amp; Scientific Conclusion", h1))
    story.append(Paragraph(f"<b>Best-Fitting Model:</b> {comparison.get('best_model', 'Unavailable')}", body))
    story.append(Paragraph(f"<b>Evaluation Explanation:</b> {comparison.get('explanation', '')}", body))
    story.append(
        Paragraph(
            "<b>Biological Context &amp; Conclusion:</b> Growth in a real bacterial culture is limited by the depletion "
            "of nutrients and oxygen, which reduces the resources available for reproduction. Accumulation of metabolic "
            "waste products and changes in environmental conditions, such as pH, can also slow growth and eventually limit "
            "the population. Based on quantitative regression metrics (R² and RMSE), the selected mathematical model "
            "most accurately captures the observed population dynamics in this dataset.",
            body,
        )
    )

    doc.build(
        story,
        onFirstPage=lambda c, d: _build_cover_canvas(c, d, is_sample, source_name),
        onLaterPages=_build_later_canvas,
    )
    buffer.seek(0)
    return buffer.getvalue()


def generate_results_csv(
    df: pd.DataFrame,
    exp_phase_result: dict[str, Any],
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
    comparison: dict[str, Any],
) -> bytes:
    """Export observed data, fitted predictions, and summary metrics to CSV."""
    export_df = df.copy()
    if exp_phase_result.get("success"):
        export_df["Exponential_GrowthPhase_Pred"] = exp_phase_result["y_pred_all"]
    if exp_full_result.get("success"):
        export_df["Exponential_FullCurve_Pred"] = exp_full_result["y_pred_all"]
    if log_result.get("success"):
        export_df["Logistic_Pred"] = log_result["y_pred_all"]

    # Append summary metadata block cleanly at bottom or separate columns? Better: clean tidy table with summary rows
    summary_lines = [
        "# BIOGROWTH LAB - MODEL SUMMARY RESULTS",
        f"# Best-Fitting Model,{comparison.get('best_model', 'N/A')}",
        f"# Exponential Growth Rate (Growth Phase mu),{exp_phase_result.get('growth_rate', 'N/A')}",
        f"# Exponential Growth Rate (Full Curve mu),{exp_full_result.get('growth_rate', 'N/A')}",
        f"# Exponential R2 (Full Curve),{exp_full_result.get('full_r2', 'N/A')}",
        f"# Exponential RMSE (Full Curve),{exp_full_result.get('full_rmse', 'N/A')}",
        f"# Logistic Growth Rate (r),{log_result.get('growth_rate', 'N/A')}",
        f"# Logistic Carrying Capacity (K),{log_result.get('carrying_capacity', 'N/A')}",
        f"# Logistic R2,{log_result.get('r2', 'N/A')}",
        f"# Logistic RMSE,{log_result.get('rmse', 'N/A')}",
        "",
    ]
    csv_body = export_df.to_csv(index=False)
    return ("\n".join(summary_lines) + csv_body).encode("utf-8")
