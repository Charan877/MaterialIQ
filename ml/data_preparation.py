"""Load and prepare material-level price time series from MaterialIQ SQLite."""
from __future__ import annotations

import sqlite3
from typing import Any

import pandas as pd


def load_material_price_series(
    connection: sqlite3.Connection,
    material_id: int,
    *,
    include_sample: bool = True,
    supplier_id: int | None = None,
) -> dict[str, Any]:
    """Return a cleaned daily price series and its provenance metadata.

    When supplier_id is omitted, multiple quotations for the same material and
    date are combined using the median. This produces an indicative material-
    level reference series; it is not a supplier-specific quote.
    """
    query = """
        SELECT pr.material_id, pr.supplier_id, pr.price, pr.unit,
               pr.recorded_date, pr.is_sample, m.name AS material_name,
               m.category AS material_category
        FROM price_records AS pr
        JOIN materials AS m ON m.id = pr.material_id
        WHERE pr.material_id = ?
          AND pr.price > 0
          AND pr.recorded_date IS NOT NULL
    """
    params: list[Any] = [material_id]

    if not include_sample:
        query += " AND pr.is_sample = 0"
    if supplier_id is not None:
        query += " AND pr.supplier_id = ?"
        params.append(supplier_id)

    query += " ORDER BY pr.recorded_date ASC, pr.id ASC"
    rows = connection.execute(query, params).fetchall()
    columns = [
        "material_id", "supplier_id", "price", "unit", "recorded_date",
        "is_sample", "material_name", "material_category",
    ]
    raw = pd.DataFrame([dict(row) for row in rows], columns=columns)

    if raw.empty:
        return {
            "series": pd.DataFrame(columns=["date", "price"]),
            "material_id": material_id,
            "material_name": None,
            "category": None,
            "unit": None,
            "raw_observations": 0,
            "unique_dates": 0,
            "sample_observations": 0,
            "verified_observations": 0,
            "data_origin": "no_data",
            "aggregation": "supplier-specific" if supplier_id is not None else "daily median across suppliers",
            "supplier_id": supplier_id,
        }

    raw["recorded_date"] = pd.to_datetime(raw["recorded_date"], errors="coerce")
    raw["price"] = pd.to_numeric(raw["price"], errors="coerce")
    raw["is_sample"] = pd.to_numeric(raw["is_sample"], errors="coerce").fillna(1).astype(int)
    raw = raw.dropna(subset=["recorded_date", "price"])
    raw = raw[raw["price"] > 0]
    if raw.empty:
        return {
            "series": pd.DataFrame(columns=["date", "price"]),
            "material_id": material_id,
            "material_name": None,
            "category": None,
            "unit": None,
            "raw_observations": 0,
            "unique_dates": 0,
            "sample_observations": 0,
            "verified_observations": 0,
            "data_origin": "no_data",
            "aggregation": "supplier-specific" if supplier_id is not None else "daily median across suppliers",
            "supplier_id": supplier_id,
        }

    # A material must not mix measurement units in one time series.
    units = sorted(raw["unit"].dropna().astype(str).unique().tolist())
    if len(units) > 1:
        raise ValueError(
            "This material contains multiple price units. Clean the unit data "
            "before training a single forecasting series."
        )

    # Median reduces the influence of unusually high/low supplier quotations.
    grouped = (
        raw.groupby(raw["recorded_date"].dt.normalize())["price"]
        .median()
        .rename("price")
        .reset_index()
        .rename(columns={"recorded_date": "date"})
        .sort_values("date")
        .reset_index(drop=True)
    )

    sample_count = int((raw["is_sample"] == 1).sum())
    verified_count = int((raw["is_sample"] == 0).sum())
    if sample_count and verified_count:
        origin = "mixed"
    elif sample_count:
        origin = "sample_only"
    else:
        origin = "verified_only"

    return {
        "series": grouped,
        "material_id": int(material_id),
        "material_name": str(raw["material_name"].iloc[0]),
        "category": str(raw["material_category"].iloc[0]),
        "unit": units[0] if units else None,
        "raw_observations": int(len(raw)),
        "unique_dates": int(len(grouped)),
        "sample_observations": sample_count,
        "verified_observations": verified_count,
        "data_origin": origin,
        "aggregation": "supplier-specific" if supplier_id is not None else "daily median across suppliers",
        "supplier_id": supplier_id,
    }


def validate_series(series: pd.DataFrame, minimum_points: int = 3) -> tuple[bool, str]:
    """Check whether a series can be used for a basic experimental forecast."""
    if series is None or series.empty:
        return False, "No usable price observations were found."
    if "date" not in series.columns or "price" not in series.columns:
        return False, "The prepared dataset must contain date and price columns."
    clean = series.dropna(subset=["date", "price"])
    if len(clean) < minimum_points:
        return False, f"At least {minimum_points} distinct dated observations are required; found {len(clean)}."
    if (pd.to_numeric(clean["price"], errors="coerce") <= 0).any():
        return False, "Prices must be positive numbers."
    if not pd.to_datetime(clean["date"], errors="coerce").is_monotonic_increasing:
        return False, "Observations must be sorted from oldest to newest."
    return True, "Dataset is suitable for an experimental baseline forecast."
