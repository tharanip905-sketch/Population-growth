"""Model evaluation metrics and automatic model comparison utilities."""

from __future__ import annotations

from typing import Any

import numpy as np

try:
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
except (ImportError, OSError):
    # Exact mathematical fallbacks if compiled sklearn extensions are blocked by OS policy
    def r2_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        y_t = np.asarray(y_true, dtype=np.float64)
        y_p = np.asarray(y_pred, dtype=np.float64)
        ss_res = float(np.sum((y_t - y_p) ** 2))
        ss_tot = float(np.sum((y_t - np.mean(y_t)) ** 2))
        return 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

    def mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        y_t = np.asarray(y_true, dtype=np.float64)
        y_p = np.asarray(y_pred, dtype=np.float64)
        return float(np.mean((y_t - y_p) ** 2))

    def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        y_t = np.asarray(y_true, dtype=np.float64)
        y_p = np.asarray(y_pred, dtype=np.float64)
        return float(np.mean(np.abs(y_t - y_p)))


def compute_regression_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    n_params: int = 2,
) -> dict[str, float]:
    """Compute regression evaluation metrics using scikit-learn and information criteria."""
    y_t = np.asarray(y_true, dtype=np.float64)
    y_p = np.asarray(y_pred, dtype=np.float64)
    n = len(y_t)

    r2 = float(r2_score(y_t, y_p)) if n >= 2 and np.var(y_t) > 0 else float("nan")
    mse = float(mean_squared_error(y_t, y_p))
    rmse = float(np.sqrt(mse))
    mae = float(mean_absolute_error(y_t, y_p))
    residuals = y_t - y_p
    sse = float(np.sum(residuals**2))
    max_error = float(np.max(np.abs(residuals)))

    # Akaike and Bayesian Information Criteria (assuming Gaussian errors)
    safe_sse = max(sse, 1e-12)
    aic = float(n * np.log(safe_sse / max(n, 1)) + 2 * n_params)
    bic = float(n * np.log(safe_sse / max(n, 1)) + n_params * np.log(max(n, 1)))

    return {
        "r2": r2,
        "rmse": rmse,
        "mae": mae,
        "sse": sse,
        "max_error": max_error,
        "aic": aic,
        "bic": bic,
    }


def compare_models(
    exp_full_result: dict[str, Any],
    log_result: dict[str, Any],
) -> dict[str, Any]:
    """Compare Exponential and Logistic models on the full observed average curve.

    Never assumes either model always wins; decides purely from actual calculated
    R² and RMSE metrics (using full_r2 / full_rmse for Exponential and r2 / rmse for Logistic).
    """
    exp_ok = bool(exp_full_result.get("success"))
    log_ok = bool(log_result.get("success"))

    if not exp_ok and not log_ok:
        return {
            "success": False,
            "best_model": "Unavailable",
            "best_r2": float("nan"),
            "best_rmse": float("nan"),
            "explanation": (
                "Neither the Exponential nor the Logistic model could be reliably fitted to this dataset."
            ),
        }

    if exp_ok and not log_ok:
        exp_r2 = float(exp_full_result["full_r2"])
        exp_rmse = float(exp_full_result["full_rmse"])
        return {
            "success": True,
            "best_model": "Exponential",
            "best_r2": exp_r2,
            "best_rmse": exp_rmse,
            "exp_r2": exp_r2,
            "exp_rmse": exp_rmse,
            "log_r2": float("nan"),
            "log_rmse": float("nan"),
            "explanation": (
                f"The Exponential model is selected because it fitted reliably "
                f"(R² = {exp_r2:.4f}, RMSE = {exp_rmse:.4f}), whereas the Logistic model could not converge "
                f"reliably on this dataset."
            ),
        }

    if log_ok and not exp_ok:
        log_r2 = float(log_result["r2"])
        log_rmse = float(log_result["rmse"])
        return {
            "success": True,
            "best_model": "Logistic",
            "best_r2": log_r2,
            "best_rmse": log_rmse,
            "exp_r2": float("nan"),
            "exp_rmse": float("nan"),
            "log_r2": log_r2,
            "log_rmse": log_rmse,
            "explanation": (
                f"The Logistic model is selected because it fitted reliably "
                f"(R² = {log_r2:.4f}, RMSE = {log_rmse:.4f}), whereas the Exponential model could not converge "
                f"reliably on this dataset."
            ),
        }

    exp_r2 = float(exp_full_result["full_r2"])
    exp_rmse = float(exp_full_result["full_rmse"])
    log_r2 = float(log_result["r2"])
    log_rmse = float(log_result["rmse"])

    r2_diff = log_r2 - exp_r2
    rmse_diff = exp_rmse - log_rmse

    def _fmt_pair(a: float, b: float) -> tuple[str, str]:
        sa, sb = f"{a:.4f}", f"{b:.4f}"
        if sa == sb and abs(a - b) > 1e-9:
            return f"{a:.6f}", f"{b:.6f}"
        return sa, sb

    # Compare objectively using R² and RMSE
    if abs(r2_diff) < 1e-7 and abs(rmse_diff) < 1e-7:
        # Essentially identical statistical fit: prefer simpler 2-parameter Exponential by parsimony
        best_model = "Exponential"
        best_r2, best_rmse = exp_r2, exp_rmse
        explanation = (
            f"Both models achieve nearly identical accuracy (Exponential R² = {exp_r2:.4f}, "
            f"RMSE = {exp_rmse:.4f}; Logistic R² = {log_r2:.4f}, RMSE = {log_rmse:.4f}). "
            f"The Exponential model is selected by model parsimony because it uses fewer parameters "
            f"without sacrificing goodness of fit."
        )
    elif log_r2 > exp_r2 and log_rmse < exp_rmse:
        best_model = "Logistic"
        best_r2, best_rmse = log_r2, log_rmse
        r2_hi, r2_lo = _fmt_pair(log_r2, exp_r2)
        rm_lo, rm_hi = _fmt_pair(log_rmse, exp_rmse)
        explanation = (
            f"The Logistic model provides the better fit because it demonstrates a higher R² score "
            f"({r2_hi} vs {r2_lo}) and lower RMSE ({rm_lo} vs {rm_hi})."
        )
    elif exp_r2 > log_r2 and exp_rmse < exp_rmse_safe(log_rmse):
        best_model = "Exponential"
        best_r2, best_rmse = exp_r2, exp_rmse
        r2_hi, r2_lo = _fmt_pair(exp_r2, log_r2)
        rm_lo, rm_hi = _fmt_pair(exp_rmse, log_rmse)
        explanation = (
            f"The Exponential model provides the better fit because it demonstrates a higher R² score "
            f"({r2_hi} vs {r2_lo}) and lower RMSE ({rm_lo} vs {rm_hi})."
        )
    else:
        # Fallback if floating-point rounding causes one metric to tie while the other differs
        if log_rmse <= exp_rmse and log_r2 >= exp_r2:
            best_model = "Logistic"
            best_r2, best_rmse = log_r2, log_rmse
            r2_hi, r2_lo = _fmt_pair(log_r2, exp_r2)
            rm_lo, rm_hi = _fmt_pair(log_rmse, exp_rmse)
            explanation = (
                f"The Logistic model provides the better fit because it demonstrates a higher R² score "
                f"({r2_hi} vs {r2_lo}) and lower RMSE ({rm_lo} vs {rm_hi})."
            )
        else:
            best_model = "Exponential"
            best_r2, best_rmse = exp_r2, exp_rmse
            r2_hi, r2_lo = _fmt_pair(exp_r2, log_r2)
            rm_lo, rm_hi = _fmt_pair(exp_rmse, log_rmse)
            explanation = (
                f"The Exponential model provides the better fit because it demonstrates a higher R² score "
                f"({r2_hi} vs {r2_lo}) and lower RMSE ({rm_lo} vs {rm_hi})."
            )

    return {
        "success": True,
        "best_model": best_model,
        "best_r2": best_r2,
        "best_rmse": best_rmse,
        "exp_r2": exp_r2,
        "exp_rmse": exp_rmse,
        "log_r2": log_r2,
        "log_rmse": log_rmse,
        "explanation": explanation,
    }


def exp_rmse_safe(val: float) -> float:
    return float(val)
