"""Chronological holdout evaluation for MaterialIQ baseline models."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .baseline_models import (
    linear_trend_forecast,
    moving_average_forecast,
    naive_forecast,
)


def calculate_metrics(actual, predicted) -> dict[str, float | None]:
    actual_values = np.asarray(actual, dtype=float)
    predicted_values = np.asarray(predicted, dtype=float)
    if len(actual_values) == 0 or len(actual_values) != len(predicted_values):
        raise ValueError("Actual and predicted values must have equal non-zero lengths.")
    errors = actual_values - predicted_values
    mae = float(np.mean(np.abs(errors)))
    rmse = float(math.sqrt(np.mean(errors ** 2)))
    nonzero = actual_values != 0
    mape = (
        float(np.mean(np.abs(errors[nonzero] / actual_values[nonzero])) * 100)
        if nonzero.any() else None
    )
    return {"mae": mae, "rmse": rmse, "mape": mape}


def evaluate_baselines(series: pd.DataFrame, test_size: int = 2) -> dict:
    """Train on earlier observations and evaluate on the latest holdout dates."""
    clean = series.dropna(subset=["date", "price"]).copy()
    clean["date"] = pd.to_datetime(clean["date"])
    clean = clean.sort_values("date").reset_index(drop=True)
    if test_size < 1:
        raise ValueError("test_size must be at least 1")
    if len(clean) < test_size + 3:
        raise ValueError(
            f"At least {test_size + 3} observations are required for "
            f"{test_size} test observations and 3 training observations."
        )

    split = len(clean) - test_size
    train = clean.iloc[:split]
    test = clean.iloc[split:]
    train_prices = train["price"].to_numpy(dtype=float)
    actual = test["price"].to_numpy(dtype=float)
    future_dates = test["date"]

    predictions = {
        "Naive (last observed price)": naive_forecast(train_prices, len(test)),
        "Moving Average (last 3)": moving_average_forecast(train_prices, len(test), window=3),
        "Linear Regression": linear_trend_forecast(
            train_prices, train["date"], future_dates
        ),
    }

    results = []
    for name, predicted in predictions.items():
        metrics = calculate_metrics(actual, predicted)
        results.append({
            "model": name,
            **metrics,
            "predictions": [float(value) for value in predicted],
        })
    results.sort(key=lambda item: item["mae"])

    return {
        "training_observations": int(len(train)),
        "testing_observations": int(len(test)),
        "train_end_date": train["date"].iloc[-1].date().isoformat(),
        "test_start_date": test["date"].iloc[0].date().isoformat(),
        "actual": [float(value) for value in actual],
        "test_dates": [value.date().isoformat() for value in future_dates],
        "models": results,
        "best_model_by_mae": results[0]["model"],
        "evaluation_note": "Chronological holdout on the available dataset; small test sets make metrics indicative, not conclusive.",
    }
