"""High-level experimental forecasting functions with data freshness audits."""
from __future__ import annotations

import datetime
from typing import Any
import pandas as pd

from .baseline_models import (
    linear_trend_forecast,
    moving_average_forecast,
    naive_forecast,
)
from .data_preparation import load_material_price_series, validate_series
from .evaluation import evaluate_baselines


def assess_data_freshness(
    latest_date: datetime.date | str | None,
    current_date: datetime.date | None = None,
    freshness_threshold_days: int = 30,
) -> dict[str, Any]:
    """Assess whether historical quotation data is fresh or stale relative to current_date."""
    if current_date is None:
        current_date = datetime.date.today()

    if latest_date is None:
        return {
            "status": "INSUFFICIENT",
            "days_since_latest": None,
            "latest_date": None,
            "current_date": current_date.isoformat(),
            "threshold_days": freshness_threshold_days,
            "message": "No historical quotation records exist to assess data freshness.",
        }

    if isinstance(latest_date, str):
        latest_dt = datetime.date.fromisoformat(latest_date[:10])
    elif isinstance(latest_date, pd.Timestamp):
        latest_dt = latest_date.date()
    else:
        latest_dt = latest_date

    days_diff = (current_date - latest_dt).days

    if days_diff <= freshness_threshold_days:
        status = "FRESH"
        message = (
            f"Quotation data is fresh ({days_diff} days old; within the "
            f"{freshness_threshold_days}-day threshold)."
        )
    else:
        status = "STALE"
        message = (
            f"Historical quotation data is stale: the latest recorded quotation was on "
            f"{latest_dt.isoformat()} ({days_diff} days ago; exceeds {freshness_threshold_days}-day threshold). "
            f"Projections beginning after {latest_dt.isoformat()} represent historical-origin "
            f"benchmarks and must not be interpreted as live current market predictions."
        )

    return {
        "status": status,
        "days_since_latest": days_diff,
        "latest_date": latest_dt.isoformat(),
        "current_date": current_date.isoformat(),
        "threshold_days": freshness_threshold_days,
        "message": message,
    }


def build_material_forecast(
    connection,
    material_id: int,
    *,
    horizon_days: int = 30,
    include_sample: bool = True,
    supplier_id: int | None = None,
    as_of_date: datetime.date | None = None,
    freshness_threshold_days: int = 30,
) -> dict:
    """Prepare, evaluate and forecast one material price series with freshness metadata."""
    if horizon_days < 1 or horizon_days > 365:
        raise ValueError("horizon_days must be between 1 and 365")

    if as_of_date is None:
        as_of_date = datetime.date.today()

    dataset = load_material_price_series(
        connection,
        material_id,
        include_sample=include_sample,
        supplier_id=supplier_id,
    )
    series = dataset["series"]
    valid, message = validate_series(series, minimum_points=3)
    if not valid:
        freshness = assess_data_freshness(
            None,
            current_date=as_of_date,
            freshness_threshold_days=freshness_threshold_days,
        )
        freshness["status"] = "INSUFFICIENT"
        freshness["message"] = message
        return {
            "status": "insufficient_data",
            "message": message,
            "dataset": dataset,
            "freshness": freshness,
        }

    dates = pd.to_datetime(series["date"])
    prices = series["price"].to_numpy(dtype=float)
    last_date = dates.iloc[-1]
    last_date_obj = last_date.date()

    # Historical-origin forecast: starts the day immediately following the last observed quotation
    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1), periods=horizon_days, freq="D"
    )
    forecast_start_date = future_dates[0].date().isoformat()
    forecast_end_date = future_dates[-1].date().isoformat()

    # Data freshness assessment
    freshness = assess_data_freshness(
        last_date_obj,
        current_date=as_of_date,
        freshness_threshold_days=freshness_threshold_days,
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

    # Provenance and warning synthesis
    is_sample_source = dataset["data_origin"] in {"sample_only", "mixed"}
    if is_sample_source:
        warning_text = (
            "DEMONSTRATION DATA: this forecast is based on sample quotations and "
            "must not be treated as a live market-price prediction."
        )
    else:
        warning_text = "Forecasts are experimental and should be validated against more real quotations."

    if freshness["status"] == "STALE":
        warning_text += (
            f" STALE DATA: The latest observation was recorded on {last_date_obj.isoformat()} "
            f"({freshness['days_since_latest']} days ago). The projected period ({forecast_start_date} "
            f"to {forecast_end_date}) is an historical-origin baseline and cannot account for unobserved market changes."
        )

    return {
        "status": "ok",
        "message": "Experimental forecast generated from the selected historical series.",
        "dataset": {key: value for key, value in dataset.items() if key != "series"},
        "history": [
            {"date": row.date.date().isoformat(), "price": float(row.price)}
            for row in series.itertuples(index=False)
        ],
        "forecast_dates": {
            "latest_historical_date": last_date_obj.isoformat(),
            "forecast_start_date": forecast_start_date,
            "forecast_end_date": forecast_end_date,
            "horizon_days": horizon_days,
            "projection_type": "historical_origin",
        },
        "freshness": freshness,
        "forecasts": forecast_rows,
        "evaluation": evaluation,
        "evaluation_message": evaluation_message,
        "warning": warning_text,
    }
