"""Logistic bacterial population growth model and curve fitting."""

from __future__ import annotations

import warnings
from typing import Any

import numpy as np
from scipy.optimize import OptimizeWarning, curve_fit

from utils.model_evaluation import compute_regression_metrics


def logistic_growth(t: np.ndarray | float, n0: float, k: float, r: float) -> np.ndarray | float:
    """Calculate bacterial population using the logistic growth equation.

    N(t) = K / (1 + ((K - N0) / N0) * exp(-r * t))

    Parameters
    ----------
    t : array-like or float
        Time values.
    n0 : float
        Initial population (OD600 at t = 0).
    k : float
        Carrying capacity (maximum sustainable OD600).
    r : float
        Intrinsic logistic growth rate.

    Returns
    -------
    np.ndarray or float
        Predicted population at time t.
    """
    t_arr = np.asarray(t, dtype=np.float64)
    safe_n0 = max(float(n0), 1e-9)
    exponent = np.clip(-r * t_arr, -500.0, 500.0)
    ratio = (k - safe_n0) / safe_n0
    denominator = 1.0 + ratio * np.exp(exponent)
    denominator = np.where(np.abs(denominator) < 1e-12, 1e-12, denominator)
    result = k / denominator
    return float(result) if np.ndim(t) == 0 else result


def fit_logistic_model(time: np.ndarray, population: np.ndarray) -> dict[str, Any]:
    """Fit N(t) = K / (1 + ((K - N0)/N0) * exp(-r*t)) using scipy.optimize.curve_fit."""
    t_all = np.asarray(time, dtype=np.float64)
    y_all = np.asarray(population, dtype=np.float64)

    if len(t_all) < 4 or len(t_all) != len(y_all):
        return {
            "success": False,
            "model_name": "Logistic",
            "error": "At least 4 valid time-population observations are required to fit the 3-parameter logistic model.",
        }

    if np.any(~np.isfinite(t_all)) or np.any(~np.isfinite(y_all)):
        return {
            "success": False,
            "model_name": "Logistic",
            "error": "Dataset contains non-finite values that prevent curve fitting.",
        }

    if np.ptp(t_all) <= 0:
        return {
            "success": False,
            "model_name": "Logistic",
            "error": "Time values must span a positive range to fit the logistic model.",
        }

    if np.ptp(y_all) <= 1e-9:
        return {
            "success": False,
            "model_name": "Logistic",
            "error": "Observed OD600 values are constant; growth rate and carrying capacity cannot be estimated.",
        }

    y_min = max(float(np.min(y_all)), 1e-5)
    y_max = max(float(np.max(y_all)), y_min * 1.1)
    t_span = max(float(np.ptp(t_all)), 1e-3)

    # Estimate slope around steepest growth
    dt = np.diff(t_all)
    dy = np.diff(y_all)
    valid_dt = np.where(dt > 1e-9, dt, 1e-9)
    max_slope = max(float(np.max(dy / valid_dt)), 1e-4)

    k_guess = y_max * 1.05
    n0_guess = max(float(y_all[0]), 1e-4)
    if n0_guess >= k_guess:
        n0_guess = y_min * 0.8
    r_guess = float(np.clip((4.0 * max_slope) / max(k_guess, 1e-4), 0.05, 5.0))

    k_upper = max(y_max * 25.0, 50.0)
    lower_bounds = [1e-6, max(y_max * 0.5, 1e-4), 1e-6]
    upper_bounds = [max(y_max * 2.0, 10.0), k_upper, min(20.0, 50.0 / t_span + 5.0)]

    candidate_guesses = [
        [n0_guess, k_guess, r_guess],
        [max(y_min, 1e-3), y_max * 1.15, max(r_guess * 0.6, 0.2)],
        [max(y_min * 0.5, 1e-3), y_max * 1.5, 0.5],
    ]

    best_fit = None
    best_sse = float("inf")

    for guess in candidate_guesses:
        clipped_guess = [
            float(np.clip(guess[i], lower_bounds[i] * 1.05, upper_bounds[i] * 0.95))
            for i in range(3)
        ]
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", OptimizeWarning)
                popt, pcov = curve_fit(
                    logistic_growth,
                    t_all,
                    y_all,
                    p0=clipped_guess,
                    bounds=(lower_bounds, upper_bounds),
                    maxfev=15000,
                )
            pred = logistic_growth(t_all, float(popt[0]), float(popt[1]), float(popt[2]))
            if np.all(np.isfinite(pred)):
                sse = float(np.sum((y_all - pred) ** 2))
                if sse < best_sse:
                    best_sse = sse
                    best_fit = (popt, pcov, pred)
        except Exception:
            continue

    if best_fit is None:
        return {
            "success": False,
            "model_name": "Logistic",
            "error": (
                "Logistic curve fitting failed to converge reliably on this dataset. "
                "Ensure the data exhibits a valid growth trajectory."
            ),
        }

    popt, pcov, y_pred = best_fit
    n0_est, k_est, r_est = float(popt[0]), float(popt[1]), float(popt[2])

    metrics = compute_regression_metrics(y_all, y_pred, n_params=3)

    if pcov is not None and np.all(np.isfinite(pcov)):
        perr = np.sqrt(np.maximum(np.diag(pcov), 0.0))
        n0_se, k_se, r_se = float(perr[0]), float(perr[1]), float(perr[2])
    else:
        n0_se = k_se = r_se = float("nan")

    fit_warnings: list[str] = []
    if k_est >= 0.9 * k_upper:
        fit_warnings.append(
            "Estimated carrying capacity (K) is near the upper search bound, suggesting the dataset may not have "
            "reached deceleration or stationary phase yet."
        )
    if k_est <= n0_est:
        fit_warnings.append(
            "Estimated carrying capacity is not strictly above initial population; growth may be flat or declining."
        )
    if np.isfinite(k_se) and k_est > 0 and (k_se / k_est) > 0.5:
        fit_warnings.append(
            "Carrying capacity estimate has high statistical uncertainty because the plateau is not strongly defined."
        )
    if metrics["r2"] < 0.5:
        fit_warnings.append(
            f"Low R² ({metrics['r2']:.4f}) indicates the logistic model does not represent this dataset well."
        )

    inflection_time = None
    if k_est > n0_est > 0 and r_est > 1e-6:
        inflection_time = float(np.log((k_est - n0_est) / n0_est) / r_est)
    max_growth_rate = float((r_est * k_est) / 4.0)

    return {
        "success": True,
        "model_name": "Logistic",
        "equation": "N(t) = K / (1 + ((K - N0) / N0) × exp(-rt))",
        "n0": n0_est,
        "carrying_capacity": k_est,
        "growth_rate": r_est,
        "n0_se": n0_se,
        "carrying_capacity_se": k_se,
        "growth_rate_se": r_se,
        "inflection_time": inflection_time,
        "max_growth_rate": max_growth_rate,
        "t_all": t_all,
        "y_all": y_all,
        "y_pred_all": y_pred,
        "r2": metrics["r2"],
        "rmse": metrics["rmse"],
        "mae": metrics["mae"],
        "aic": metrics["aic"],
        "bic": metrics["bic"],
        "warnings": fit_warnings,
    }
