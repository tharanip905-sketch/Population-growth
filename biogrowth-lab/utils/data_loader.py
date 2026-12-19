"""Data generation, loading, validation, and statistics utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

EXPECTED_COLUMNS = ["Time", "Repeat_1", "Repeat_2", "Repeat_3"]
REPEAT_COLUMNS = ["Repeat_1", "Repeat_2", "Repeat_3"]
SAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_growth_data.csv"


def generate_sample_data(seed: int = 42) -> pd.DataFrame:
    """Generate a realistic simulated bacterial growth dataset (OD600 over 12 hours).

    Note: These values are mathematically simulated sample data for demonstration
    and modelling purposes, not actual laboratory measurements.
    """
    rng = np.random.default_rng(seed)
    time = np.arange(0.0, 12.5, 0.5)

    def _sim_curve(n0: float, k: float, r: float, noise_sd: float) -> np.ndarray:
        ideal = k / (1.0 + ((k - n0) / n0) * np.exp(-r * time))
        noise = rng.normal(0.0, noise_sd, size=len(time))
        # Ensure initial point stays realistic and all OD600 remain positive
        noisy = np.maximum(ideal + noise * (0.35 + 0.65 * (ideal / k)), 0.015)
        return np.round(noisy, 4)

    repeat_1 = _sim_curve(n0=0.052, k=1.88, r=0.74, noise_sd=0.016)
    repeat_2 = _sim_curve(n0=0.050, k=1.84, r=0.71, noise_sd=0.015)
    repeat_3 = _sim_curve(n0=0.054, k=1.80, r=0.69, noise_sd=0.017)

    return pd.DataFrame(
        {
            "Time": np.round(time, 2),
            "Repeat_1": repeat_1,
            "Repeat_2": repeat_2,
            "Repeat_3": repeat_3,
        }
    )


def ensure_sample_csv(path: Path = SAMPLE_DATA_PATH) -> Path:
    """Ensure the default sample CSV exists on disk and return its path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        df = generate_sample_data()
        df.to_csv(path, index=False)
    return path


def load_sample_data() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load and validate the default simulated sample dataset."""
    csv_path = ensure_sample_csv()
    raw_df = pd.read_csv(csv_path)
    prepared_df, report = validate_and_prepare_dataframe(raw_df, missing_strategy="drop")
    if prepared_df is None:
        raw_df = generate_sample_data()
        prepared_df, report = validate_and_prepare_dataframe(raw_df, missing_strategy="drop")
    report["is_sample_data"] = True
    report["source_name"] = "Simulated Sample Dataset (sample_growth_data.csv)"
    return prepared_df, report


def validate_and_prepare_dataframe(
    raw_df: pd.DataFrame,
    missing_strategy: str = "drop",
) -> tuple[pd.DataFrame | None, dict[str, Any]]:
    """Validate uploaded or loaded bacterial growth DataFrame and compute summary columns.

    Parameters
    ----------
    raw_df : pd.DataFrame
        Input DataFrame to validate.
    missing_strategy : {'drop', 'interpolate'}
        How to handle missing numeric values if present.

    Returns
    -------
    tuple[pd.DataFrame | None, dict]
        Prepared DataFrame (with Average_OD600 and Std_OD600 added) or None on fatal error,
        plus a structured validation report dict.
    """
    report: dict[str, Any] = {
        "valid": False,
        "errors": [],
        "warnings": [],
        "missing_count": 0,
        "missing_by_column": {},
        "rows_before": int(len(raw_df)) if raw_df is not None else 0,
        "rows_after": 0,
        "stats": {},
    }

    if raw_df is None or raw_df.empty:
        report["errors"].append("The dataset is empty. Please upload a file containing growth observations.")
        return None, report

    df = raw_df.copy()
    df.columns = [str(col).strip() for col in df.columns]

    missing_cols = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing_cols:
        report["errors"].append(
            f"Incorrect or missing column name(s): {', '.join(missing_cols)}. "
            f"Expected columns: {', '.join(EXPECTED_COLUMNS)}. "
            f"Found columns: {', '.join(df.columns.tolist())}."
        )
        return None, report

    extra_cols = [col for col in df.columns if col not in EXPECTED_COLUMNS]
    if extra_cols:
        report["warnings"].append(
            f"Ignoring extra column(s) not used in analysis: {', '.join(extra_cols)}."
        )

    df = df[EXPECTED_COLUMNS].copy()

    # Coerce to numeric and inspect non-numeric / missing values
    coerced = pd.DataFrame()
    non_numeric_issues: list[str] = []
    for col in EXPECTED_COLUMNS:
        orig_na = df[col].isna()
        num_col = pd.to_numeric(df[col], errors="coerce")
        became_na = num_col.isna() & ~orig_na
        if int(became_na.sum()) > 0:
            non_numeric_issues.append(f"{col} ({int(became_na.sum())} non-numeric cell(s))")
        coerced[col] = num_col

    if non_numeric_issues:
        report["warnings"].append(
            "Converted non-numeric entries to missing values in: " + ", ".join(non_numeric_issues) + "."
        )

    # Replace infinite values with NaN
    coerced = coerced.replace([np.inf, -np.inf], np.nan)

    missing_by_col = {col: int(coerced[col].isna().sum()) for col in EXPECTED_COLUMNS}
    total_missing = sum(missing_by_col.values())
    report["missing_count"] = total_missing
    report["missing_by_column"] = missing_by_col

    if total_missing > 0:
        if coerced["Time"].isna().any():
            n_time_na = int(coerced["Time"].isna().sum())
            coerced = coerced.dropna(subset=["Time"])
            report["warnings"].append(
                f"Removed {n_time_na} row(s) with missing Time values."
            )

        if missing_strategy == "interpolate":
            coerced = coerced.sort_values("Time").reset_index(drop=True)
            for col in REPEAT_COLUMNS:
                if coerced[col].isna().any():
                    coerced[col] = coerced[col].interpolate(method="linear", limit_direction="both")
            coerced = coerced.dropna(subset=EXPECTED_COLUMNS)
            report["warnings"].append(
                f"Detected {total_missing} missing value(s); missing OD600 readings were linearly interpolated."
            )
        else:
            before_drop = len(coerced)
            coerced = coerced.dropna(subset=EXPECTED_COLUMNS)
            dropped = before_drop - len(coerced)
            if dropped > 0:
                report["warnings"].append(
                    f"Detected {total_missing} missing value(s); excluded {dropped} incomplete row(s)."
                )

    if len(coerced) < 4:
        report["errors"].append(
            f"Only {len(coerced)} valid observation row(s) remain after validation. "
            "At least 4 complete time points are required for reliable growth curve modelling."
        )
        return None, report

    # Sort by Time if unsorted
    if not coerced["Time"].is_monotonic_increasing:
        coerced = coerced.sort_values("Time").reset_index(drop=True)
        report["warnings"].append("Observations were sorted chronologically by Time.")
    else:
        coerced = coerced.reset_index(drop=True)

    # Check duplicate time stamps
    if coerced["Time"].duplicated().any():
        n_dups = int(coerced["Time"].duplicated().sum())
        coerced = coerced.groupby("Time", as_index=False)[REPEAT_COLUMNS].mean()
        report["warnings"].append(
            f"Detected {n_dups} duplicate Time entry/entries; averaged duplicate time points."
        )

    if len(coerced) < 4:
        report["errors"].append(
            "Fewer than 4 unique Time observations remain; cannot perform mathematical curve fitting."
        )
        return None, report

    if (coerced["Time"] < 0).any():
        report["errors"].append("Time values cannot be negative. Please provide non-negative observation times.")
        return None, report

    if (coerced[REPEAT_COLUMNS] <= 0).any().any():
        if (coerced[REPEAT_COLUMNS] < 0).any().any():
            report["errors"].append(
                "OD600 optical density measurements cannot be negative. Please check your dataset."
            )
            return None, report
        report["warnings"].append(
            "Dataset contains zero OD600 value(s); small positive offsets may be applied internally during log/model fitting."
        )

    coerced["Average_OD600"] = coerced[REPEAT_COLUMNS].mean(axis=1)
    coerced["Std_OD600"] = coerced[REPEAT_COLUMNS].std(axis=1, ddof=1).fillna(0.0)

    report["valid"] = True
    report["rows_after"] = int(len(coerced))
    report["stats"] = compute_dataset_statistics(coerced)
    return coerced, report


def compute_dataset_statistics(df: pd.DataFrame) -> dict[str, Any]:
    """Compute descriptive statistics for a validated growth DataFrame."""
    avg_series = df["Average_OD600"]
    return {
        "n_observations": int(len(df)),
        "time_min": float(df["Time"].min()),
        "time_max": float(df["Time"].max()),
        "time_span": float(df["Time"].max() - df["Time"].min()),
        "initial_od_avg": float(avg_series.iloc[0]),
        "final_od_avg": float(avg_series.iloc[-1]),
        "min_od_avg": float(avg_series.min()),
        "max_od_avg": float(avg_series.max()),
        "od_fold_change": float(avg_series.max() / max(avg_series.iloc[0], 1e-6)),
        "mean_replicate_std": float(df["Std_OD600"].mean()),
        "max_replicate_std": float(df["Std_OD600"].max()),
        "repeat_1_max": float(df["Repeat_1"].max()),
        "repeat_2_max": float(df["Repeat_2"].max()),
        "repeat_3_max": float(df["Repeat_3"].max()),
    }


def load_uploaded_file(
    uploaded_file: Any,
    missing_strategy: str = "drop",
) -> tuple[pd.DataFrame | None, dict[str, Any]]:
    """Parse an uploaded CSV or Excel file and validate it."""
    filename = str(getattr(uploaded_file, "name", "uploaded_dataset"))
    lower_name = filename.lower()

    try:
        if lower_name.endswith(".csv"):
            raw_df = pd.read_csv(uploaded_file)
        elif lower_name.endswith((".xlsx", ".xls")):
            raw_df = pd.read_excel(uploaded_file)
        else:
            return None, {
                "valid": False,
                "errors": [
                    f"Unsupported file format for '{filename}'. Please upload a .csv or .xlsx Excel file."
                ],
                "warnings": [],
                "missing_count": 0,
                "missing_by_column": {},
                "rows_before": 0,
                "rows_after": 0,
                "stats": {},
            }
    except Exception as exc:
        return None, {
            "valid": False,
            "errors": [f"Failed to read '{filename}': {exc}"],
            "warnings": [],
            "missing_count": 0,
            "missing_by_column": {},
            "rows_before": 0,
            "rows_after": 0,
            "stats": {},
        }

    prepared_df, report = validate_and_prepare_dataframe(raw_df, missing_strategy=missing_strategy)
    report["is_sample_data"] = False
    report["source_name"] = filename
    return prepared_df, report
