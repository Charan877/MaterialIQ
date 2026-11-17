"""High-level experimental forecasting functions."""
from __future__ import annotations

import pandas as pd

from .baseline_models import (
    linear_trend_forecast,
    moving_average_forecast,
    naive_forecast,
)
from .data_preparation import load_material_price_series, validate_series
from .evaluation import evaluate_baselines


def build_material_forecast(
    connection,
    material_id: int,
    *,
    horizon_days: int = 30,
    include_sample: bool = True,
    supplier_id: int | None = None,
) -> dict:
    """Prepare, evaluate and forecast one material price series."""
    if horizon_days < 1 or horizon_days > 365:
        raise ValueError("horizon_days must be between 1 and 365")

    dataset = load_material_price_series(
        connection,
        material_id,
        include_sample=include_sample,
        supplier_id=supplier_id,
    )
    series = dataset["series"]
    valid, message = validate_series(series, minimum_points=3)
    if not valid:
        return {"status": "insufficient_data", "message": message, "dataset": dataset}

    dates = pd.to_datetime(series["date"])
    prices = series["price"].to_numpy(dtype=float)
    last_date = dates.iloc[-1]
    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1), periods=horizon_days, freq="D"
    )

    forecasts = {
        "Naive (last observed price)": naive_forecast(prices, horizon_days),
        "Moving Average (last 3)": moving_average_forecast(prices, horizon_days, window=3),
    }
    if len(prices) >= 3 and dates.nunique() >= 2:
        forecasts["Linear Regression"] = linear_trend_forecast(
            prices, dates, future_dates
        )

    evaluation = None
    evaluation_message = None
    if len(series) >= 5:
        evaluation = evaluate_baselines(series, test_size=2)
    else:
        evaluation_message = (
            "Forecasts can be demonstrated, but at least 5 distinct dated "
            "observations are required for the current two-point holdout evaluation."
        )

    forecast_rows = []
    for model_name, values in forecasts.items():
        for forecast_date, value in zip(future_dates, values):
            forecast_rows.append({
                "date": forecast_date.date().isoformat(),
                "model": model_name,
                "predicted_price": max(0.0, float(value)),
            })

    return {
        "status": "ok",
        "message": "Experimental forecast generated from the selected historical series.",
        "dataset": {key: value for key, value in dataset.items() if key != "series"},
        "history": [
            {"date": row.date.date().isoformat(), "price": float(row.price)}
            for row in series.itertuples(index=False)
        ],
        "forecasts": forecast_rows,
        "evaluation": evaluation,
        "evaluation_message": evaluation_message,
        "warning": (
            "DEMONSTRATION DATA: this forecast is based on sample quotations and "
            "must not be treated as a live market-price prediction."
            if dataset["data_origin"] in {"sample_only", "mixed"}
            else "Forecasts are experimental and should be validated against more real quotations."
        ),
    }
