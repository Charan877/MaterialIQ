"""Small, transparent baseline forecasting algorithms."""
from __future__ import annotations

import numpy as np
import pandas as pd


def _values(values) -> np.ndarray:
    result = np.asarray(values, dtype=float)
    if result.ndim != 1 or len(result) == 0 or not np.isfinite(result).all():
        raise ValueError("Provide a non-empty one-dimensional array of finite prices.")
    return result


def naive_forecast(history, steps: int) -> np.ndarray:
    """Repeat the latest observed price for each future step."""
    values = _values(history)
    if steps < 1:
        raise ValueError("steps must be at least 1")
    return np.repeat(values[-1], steps).astype(float)


def moving_average_forecast(history, steps: int, window: int = 3) -> np.ndarray:
    """Repeat the mean of the most recent `window` observations."""
    values = _values(history)
    if steps < 1 or window < 1:
        raise ValueError("steps and window must be at least 1")
    estimate = float(np.mean(values[-window:]))
    return np.repeat(estimate, steps).astype(float)


def linear_trend_forecast(history, history_dates, future_dates) -> np.ndarray:
    """Fit a straight-line trend against elapsed days and extrapolate it."""
    values = _values(history)
    dates = pd.to_datetime(pd.Series(history_dates), errors="coerce")
    future = pd.to_datetime(pd.Series(future_dates), errors="coerce")
    if len(dates) != len(values) or dates.isna().any() or future.isna().any():
        raise ValueError("Valid dates matching the price history are required.")
    if len(values) < 2:
        raise ValueError("At least two observations are required for linear trend.")

    origin = dates.min()
    x = (dates - origin).dt.total_seconds().to_numpy(dtype=float) / 86400.0
    future_x = (future - origin).dt.total_seconds().to_numpy(dtype=float) / 86400.0
    if len(np.unique(x)) < 2:
        raise ValueError("At least two distinct dates are required for linear trend.")
    slope, intercept = np.polyfit(x, values, 1)
    return (slope * future_x + intercept).astype(float)
