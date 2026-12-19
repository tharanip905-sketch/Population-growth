# BIOGROWTH LAB – Bacterial Population Growth Modelling & Prediction Platform

## Project Introduction

**BioGrowth Lab** is an interactive scientific web application built with **Python** and **Streamlit** for analysing bacterial population growth measured via optical density (`OD600`). Designed for computational biology research and academic demonstration, it provides end-to-end data ingestion, replicate visualization, non-linear curve fitting, objective model comparison, deterministic growth forecasting, and automated PDF/CSV reporting.

---

## Project Objectives

Based on the scientific assignment **"Modelling Population Growth"**, BioGrowth Lab aims to:

1. Ingest triplicate bacterial optical density measurements (`Time`, `Repeat_1`, `Repeat_2`, `Repeat_3`) or generate realistic simulated sample curves on startup.
2. Visualize experimental replicates alongside the computed average growth curve and replicate variability.
3. Fit both the **Exponential Growth Model** and the **Logistic Growth Model** using `scipy.optimize.curve_fit`.
4. Estimate key biological parameters including initial population ($N_0$), intrinsic growth rates ($\mu$ and $r$), doubling time, and environmental carrying capacity ($K$).
5. Compare both models quantitatively using $R^2$ and $\text{RMSE}$ to identify which mathematical model provides the better fit for the active dataset.
6. Provide interactive growth simulation and publication-ready PDF/CSV scientific reports.

---

## Features

- **Home Dashboard**: Animated scientific hero banner, 6 live KPI cards (total observations, initial OD600, exponential growth rate, carrying capacity, best-fitting model, and $R^2$), and quick-action navigation.
- **Data Upload & Validation**: Supports `.csv` and Excel (`.xlsx`, `.xls`) files, detects incorrect or missing column names, handles missing values (`drop` or `interpolate`), displays summary statistics, and provides downloadable sample CSV data.
- **Interactive Growth Curve Analysis**: Plotly visualizations of `Repeat_1`, `Repeat_2`, `Repeat_3`, `Average_OD600`, and $\pm 1\text{ SD}$ band with hover tooltips, zoom/pan, and PNG graph export.
- **Exponential & Logistic Model Pages**: Dedicated curve-fitting diagnostics, automatic active growth-phase detection for exponential fitting, parameter tooltips, residual tables, and PNG export.
- **Automated Model Comparison**: Side-by-side Plotly chart, comparison table (`Growth rate`, `Carrying capacity`, `R² score`, `RMSE`), extended metrics (`MAE`, `AIC`, `BIC`), and dynamic explanation generated from observed scores.
- **Growth Prediction & Simulation**: Deterministic equation-based forward simulation with adjustable $N_0$, growth rate, carrying capacity, time range, reset button, and CSV export.
- **Scientific Insights & Reports**: Built-in microbiology learning modules plus one-click multi-page **ReportLab PDF** report (with cover page and embedded scientific figures) and **CSV** results export.

---

## Technologies Used

- **Python 3**
- **Streamlit** — Interactive multi-page web interface
- **NumPy & Pandas** — Numerical computation and tabular data processing
- **SciPy** (`scipy.optimize.curve_fit`) — Non-linear least-squares parameter estimation
- **Plotly & Matplotlib** — Interactive scientific charts and high-DPI static figures
- **Scikit-learn** — Regression evaluation metrics ($R^2$, MSE/RMSE, MAE)
- **ReportLab** — Multi-page PDF scientific report generation
- **OpenPyXL & Pillow** — Excel file ingestion and image rendering

---

## Project Structure

```text
biogrowth-lab/
├── .streamlit/
│   └── config.toml
├── .gitignore
├── app.py
├── requirements.txt
├── README.md
├── assets/
│   └── logo.png
├── data/
│   └── sample_growth_data.csv
├── models/
│   ├── __init__.py
│   ├── exponential.py
│   └── logistic.py
├── pages/
│   ├── __init__.py
│   ├── about.py
│   ├── dashboard.py
│   ├── data_upload.py
│   ├── exponential_model.py
│   ├── growth_analysis.py
│   ├── logistic_model.py
│   ├── model_comparison.py
│   ├── prediction.py
│   ├── reports.py
│   └── scientific_insights.py
└── utils/
    ├── __init__.py
    ├── data_loader.py
    ├── model_evaluation.py
    ├── report_generator.py
    ├── ui_theme.py
    └── visualizations.py
```

---

## Installation Instructions

1. **Clone the repository** (or navigate to the project directory):
   ```powershell
   cd "d:\Population Growth\biogrowth-lab"
   ```

2. **(Optional) Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```powershell
   python -m pip install -r requirements.txt
   ```

---

## How to Run the Application

Start the Streamlit server from the project root directory (`biogrowth-lab`):

```powershell
python -m streamlit run app.py
```

Then open the displayed local URL (typically `http://localhost:8501`) in your browser.

---

## Mathematical Models and Equations

### 1. Exponential Growth Model

Describes unlimited bacterial reproduction during the active log phase when nutrients are abundant:

$$N(t) = N_0 \cdot e^{\mu t}$$

- $N(t)$: Population optical density (`OD600`) at time $t$
- $N_0$: Initial population at $t = 0$
- $\mu$: Exponential specific growth rate ($\text{h}^{-1}$)
- $t$: Observation time ($\text{h}$)

### 2. Logistic Growth Model

Describes resource-limited bacterial growth that decelerates as the culture approaches environmental saturation:

$$N(t) = \frac{K}{1 + \left(\frac{K - N_0}{N_0}\right) e^{-r t}}$$

- $N(t)$: Population optical density (`OD600`) at time $t$
- $N_0$: Initial population at $t = 0$
- $K$: Carrying capacity (maximum sustainable `OD600`)
- $r$: Logistic intrinsic growth rate ($\text{h}^{-1}$)
- $t$: Observation time ($\text{h}$)
