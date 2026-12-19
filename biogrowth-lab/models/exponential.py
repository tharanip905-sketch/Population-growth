"""Exponential bacterial population growth model and curve fitting."""

from __future__ import annotations

import warnings
from typing import Any

import numpy as np
from scipy.optimize import OptimizeWarning, curve_fit

from utils.model_evaluation import compute_regression_metrics


def exponential_growth(t: np.ndarray | float, n0: float, mu: float) -> np.ndarray | float:
    """Calculate bacterial population using the exponential growth equation.

    N(t) = N0 * exp(mu * t)

    Parameters
    ----------
    t : array-like or float
        Time values.
    n0 : float
        Initial population (OD600 at t = 0).
    mu : float
        Exponential growth rate (per unit time).

    Returns
    -------
    np.ndarray or float
        Predicted population at time t.
    """
    t_arr = np.asarray(t, dtype=np.float64)
    exponent = np.clip(mu * t_arr, -500.0, 500.0)
    result = n0 * np.exp(exponent)
    return float(result) if np.ndim(t) == 0 else result


def detect_growth_phase(time: np.ndarray, population: np.ndarray) -> dict[str, Any]:
    """Automatically detect the primary exponential growth phase in a growth curve.

    Identifies whether the culture transitions into a decelerating / stationary
    phase and determines the end index of the active growth phase so exponential
    fitting reflects the true log-phase growth rate rather than stationary bias.
    """
    t = np.asarray(time, dtype=np.float64)
    y = np.asarray(population, dtype=np.float64)
    n = len(t)

    if n < 5:
        return {
            "end_index": n,
            "end_time": float(t[-1]),
            "start_index": 0,
            "start_time": float(t[0]),
            "has_plateau": False,
            "reason": "Dataset has fewer than 5 observations; using all points.",
        }

    # Smooth instantaneous derivatives slightly and inspect specific growth rate (1/N * dN/dt)
    dt = np.diff(t)
    dy = np.diff(y)
    valid_dt = np.where(dt > 1e-9, dt, 1e-9)
    abs_rates = dy / valid_dt

    # Moving average of absolute growth rate (window up to 3)
    if len(abs_rates) >= 3:
        kernel = np.ones(3) / 3.0
        smooth_rates = np.convolve(abs_rates, kernel, mode="same")
    else:
        smooth_rates = abs_rates

    peak_rate = float(np.max(smooth_rates))
    peak_idx = int(np.argmax(smooth_rates))

    # Relative growth rate mu_inst = d(ln N)/dt
    safe_y = np.maximum(y, 1e-6)
    rel_rates = np.diff(np.log(safe_y)) / valid_dt
    if len(rel_rates) >= 3:
        smooth_rel = np.convolve(rel_rates, np.ones(3) / 3.0, mode="same")
    else:
        smooth_rel = rel_rates

    # Check if the late stage slows down significantly compared to peak rate
    late_rate = float(np.mean(smooth_rates[-max(2, len(smooth_rates) // 5):]))
    has_plateau = peak_rate > 0 and late_rate < 0.35 * peak_rate and peak_idx < len(smooth_rates) - 2

    if not has_plateau:
        return {
            "start_index": 0,
            "start_time": float(t[0]),
            "end_index": n,
            "end_time": float(t[-1]),
            "has_plateau": False,
            "reason": "No clear stationary plateau detected; using full observation range.",
        }

    # End of exponential phase: after peak_idx (or inflection), where rate drops below 45% of peak
    # and population has reached at least ~25% of total gain, ensuring enough points to fit.
    min_points = max(4, min(6, n // 3))
    end_idx = n
    for i in range(max(peak_idx + 1, min_points - 1), len(smooth_rates)):
        if smooth_rates[i] < 0.45 * peak_rate:
            end_idx = i + 1
            break

    end_idx = max(min_points, min(end_idx, n))

    return {
        "start_index": 0,
        "start_time": float(t[0]),
        "end_index": end_idx,
        "end_time": float(t[end_idx - 1]),
        "has_plateau": True,
        "reason": (
            f"Detected active growth phase from t = {t[0]:.2f} to t = {t[end_idx - 1]:.2f} "
            f"before stationary deceleration."
        ),
    }


def fit_exponential_model(
    time: np.ndarray,
    population: np.ndarray,
    growth_phase_only: bool = False,
    custom_end_time: float | None = None,
) -> dict[str, Any]:
    """Fit N(t) = N0 * exp(mu * t) using scipy.optimize.curve_fit.

    Parameters
    ----------
    time : array-like
        Observation times.
    population : array-like
        Observed average OD600 values.
    growth_phase_only : bool, default False
        If True, fits primarily to the detected (or custom) exponential growth phase,
        while still returning predictions across the full time array.
    custom_end_time : float or None
        Optional custom cutoff time for the growth phase when growth_phase_only is True.
    """
    t_all = np.asarray(time, dtype=np.float64)
    y_all = np.asarray(population, dtype=np.float64)

    if len(t_all) < 3 or len(t_all) != len(y_all):
        return {
            "success": False,
            "model_name": "Exponential",
            "error": "At least 3 valid time-population observations are required to fit the exponential model.",
        }

    if np.any(~np.isfinite(t_all)) or np.any(~np.isfinite(y_all)):
        return {
            "success": False,
            "model_name": "Exponential",
            "error": "Dataset contains non-finite values that prevent curve fitting.",
        }

    if np.ptp(t_all) <= 0:
        return {
            "success": False,
            "model_name": "Exponential",
            "error": "Time values must span a positive range to estimate a growth rate.",
        }

    if np.ptp(y_all) <= 1e-9:
        return {
            "success": False,
            "model_name": "Exponential",
            "error": "Observed OD600 values are constant; exponential growth rate cannot be determined.",
        }

    phase_info = detect_growth_phase(t_all, y_all)

    if growth_phase_only:
        if custom_end_time is not None:
            mask = t_all <= float(custom_end_time) + 1e-9
            if int(np.sum(mask)) < 3:
                return {
                    "success": False,
                    "model_name": "Exponential",
                    "error": "Selected growth phase contains fewer than 3 data points.",
                }
            t_fit = t_all[mask]
            y_fit = y_all[mask]
            fit_end_time = float(t_fit[-1])
        else:
            end_idx = phase_info["end_index"]
            t_fit = t_all[:end_idx]
            y_fit = y_all[:end_idx]
            fit_end_time = float(t_fit[-1])
    else:
        t_fit = t_all
        y_fit = y_all
        fit_end_time = float(t_all[-1])

    # Initial guess via log-linear regression on positive values
    pos_mask = y_fit > 0
    if int(np.sum(pos_mask)) >= 2:
        t_pos = t_fit[pos_mask]
        ln_y = np.log(y_fit[pos_mask])
        slope, intercept = np.polyfit(t_pos, ln_y, 1)
        n0_guess = float(np.clip(np.exp(intercept), 1e-4, max(float(np.max(y_fit)) * 2.0, 5.0)))
        mu_guess = float(np.clip(slope, -1.0, 5.0))
    else:
        n0_guess = max(float(y_fit[0]), 1e-3)
        mu_guess = 0.2

    y_scale = max(float(np.max(y_all)), 1.0)
    t_span = max(float(np.ptp(t_fit)), 1e-3)
    mu_upper = min(20.0, 40.0 / t_span)
    lower_bounds = [1e-6, -5.0]
    upper_bounds = [y_scale * 5.0, max(mu_upper, 1.0)]
    n0_guess = float(np.clip(n0_guess, lower_bounds[0] * 1.1, upper_bounds[0] * 0.9))
    mu_guess = float(np.clip(mu_guess, lower_bounds[1] + 1e-3, upper_bounds[1] * 0.9))

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", OptimizeWarning)
            popt, pcov = curve_fit(
                exponential_growth,
                t_fit,
                y_fit,
                p0=[n0_guess, mu_guess],
                bounds=(lower_bounds, upper_bounds),
                maxfev=10000,
            )
    except Exception as exc:
        return {
            "success": False,
            "model_name": "Exponential",
            "error": f"Exponential curve fitting failed to converge: {exc}",
        }

    n0_est, mu_est = float(popt[0]), float(popt[1])
    if not (np.isfinite(n0_est) and np.isfinite(mu_est)):
        return {
            "success": False,
            "model_name": "Exponential",
            "error": "Exponential fit produced non-finite parameters.",
        }

    y_pred_fit = exponential_growth(t_fit, n0_est, mu_est)
    y_pred_all = exponential_growth(t_all, n0_est, mu_est)

    if not np.all(np.isfinite(y_pred_fit)) or not np.all(np.isfinite(y_pred_all)):
        return {
            "success": False,
            "model_name": "Exponential",
            "error": "Exponential predictions overflowed numerical limits.",
        }

    fit_metrics = compute_regression_metrics(y_fit, y_pred_fit, n_params=2)
    full_metrics = compute_regression_metrics(y_all, y_pred_all, n_params=2)

    if pcov is not None and np.all(np.isfinite(pcov)):
        perr = np.sqrt(np.maximum(np.diag(pcov), 0.0))
        n0_se, mu_se = float(perr[0]), float(perr[1])
    else:
        n0_se, mu_se = float("nan"), float("nan")

    fit_warnings: list[str] = []
    if mu_est <= 0:
        fit_warnings.append(
            "Estimated growth rate is non-positive, indicating minimal or declining growth in the fitted range."
        )
    if not growth_phase_only and phase_info["has_plateau"]:
        fit_warnings.append(
            "Dataset exhibits a stationary phase; fitting an unlimited exponential curve across all time points "
            "systematically deviates at late times."
        )
    if fit_metrics["r2"] < 0.5:
        fit_warnings.append(
            f"Low R² ({fit_metrics['r2']:.4f}) indicates the exponential model does not capture this curve well."
        )

    doubling_time = float(np.log(2.0) / mu_est) if mu_est > 1e-6 else None

    return {
        "success": True,
        "model_name": "Exponential",
        "equation": "N(t) = N0 × exp(μt)",
        "n0": n0_est,
        "growth_rate": mu_est,
        "carrying_capacity": None,
        "n0_se": n0_se,
        "growth_rate_se": mu_se,
        "doubling_time": doubling_time,
        "growth_phase_only": growth_phase_only,
        "fit_start_time": float(t_fit[0]),
        "fit_end_time": fit_end_time,
        "n_fit_points": int(len(t_fit)),
        "phase_info": phase_info,
        "t_fit": t_fit,
        "y_fit": y_fit,
        "y_pred_fit": y_pred_fit,
        "t_all": t_all,
        "y_all": y_all,
        "y_pred_all": y_pred_all,
        "r2": fit_metrics["r2"],
        "rmse": fit_metrics["rmse"],
        "mae": fit_metrics["mae"],
        "aic": fit_metrics["aic"],
        "bic": fit_metrics["bic"],
        "full_r2": full_metrics["r2"],
        "full_rmse": full_metrics["rmse"],
        "full_mae": full_metrics["mae"],
        "warnings": fit_warnings,
    }
