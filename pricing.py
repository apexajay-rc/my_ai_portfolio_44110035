"""Deterministic dataset validation and used-car comparison logic.

The LLM is deliberately not involved in selecting comparables, calculating
statistics, or deciding the Fair / High / Low verdict.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

REQUIRED_COLUMNS = [
    "car_id",
    "brand",
    "model",
    "year",
    "km_driven",
    "fuel",
    "owners",
    "price_lakhs",
]
FUEL_TYPES = {"Petrol", "Diesel", "CNG", "EV"}
NUMERIC_COLUMNS = ["year", "km_driven", "owners", "price_lakhs"]


class DatasetValidationError(ValueError):
    """Raised when an uploaded car dataset cannot safely be processed."""


def validate_dataset(data: pd.DataFrame) -> pd.DataFrame:
    """Validate and return a clean DataFrame using the required columns.

    Extra columns are ignored. Required columns are retained in the assignment's
    exact order. Invalid values produce a clear exception instead of silently
    dropping records.
    """
    if data is None or data.empty:
        raise DatasetValidationError("The uploaded CSV is empty. Add car records and try again.")

    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise DatasetValidationError(
            "Missing required column(s): " + ", ".join(missing)
        )

    clean = data.loc[:, REQUIRED_COLUMNS].copy()

    for column in ["car_id", "brand", "model", "fuel"]:
        clean[column] = clean[column].astype("string").str.strip()

    for column in NUMERIC_COLUMNS:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")

    null_columns = clean.columns[clean.isna().any()].tolist()
    if null_columns:
        raise DatasetValidationError(
            "Missing or non-numeric values found in: " + ", ".join(null_columns)
        )

    for column in ["car_id", "brand", "model", "fuel"]:
        if clean[column].eq("").any():
            raise DatasetValidationError(f"The {column} column contains blank values.")

    if clean["car_id"].duplicated().any():
        duplicate_ids = clean.loc[clean["car_id"].duplicated(), "car_id"].astype(str).tolist()
        raise DatasetValidationError(
            "Duplicate car_id value(s) found: " + ", ".join(duplicate_ids[:10])
        )

    invalid_fuel = sorted(set(clean["fuel"].astype(str)) - FUEL_TYPES)
    if invalid_fuel:
        raise DatasetValidationError(
            "Unsupported fuel value(s): " + ", ".join(invalid_fuel)
            + ". Use Petrol, Diesel, CNG or EV."
        )

    if (clean["year"] < 1950).any() or (clean["year"] > 2035).any():
        raise DatasetValidationError("Manufacturing year must be between 1950 and 2035.")
    if (clean["km_driven"] < 0).any():
        raise DatasetValidationError("Kilometres driven cannot be negative.")
    if (clean["owners"] < 1).any():
        raise DatasetValidationError("Number of owners must be at least 1.")
    if (clean["price_lakhs"] <= 0).any():
        raise DatasetValidationError("Asking price must be greater than zero.")

    # These columns are counts/whole units, so reject fractional values.
    for column in ["year", "km_driven", "owners"]:
        if ((clean[column] % 1) != 0).any():
            raise DatasetValidationError(f"The {column} column must contain whole numbers.")
        clean[column] = clean[column].astype("int64")

    clean["price_lakhs"] = clean["price_lakhs"].astype("float64")
    clean = clean.reset_index(drop=True)
    return clean


def find_comparables(
    data: pd.DataFrame,
    selected_car: dict[str, Any] | pd.Series,
    year_tolerance: int = 2,
    km_tolerance: int = 20_000,
) -> pd.DataFrame:
    """Find same-brand/model cars within the specified year and mileage bands.

    The selected car itself is excluded so its asking price cannot influence
    its own benchmark median. Bounds are inclusive.
    """
    brand = str(selected_car["brand"]).strip().casefold()
    model = str(selected_car["model"]).strip().casefold()
    selected_id = str(selected_car["car_id"])
    year = int(selected_car["year"])
    km_driven = int(selected_car["km_driven"])

    mask = (
        data["brand"].astype(str).str.strip().str.casefold().eq(brand)
        & data["model"].astype(str).str.strip().str.casefold().eq(model)
        & data["year"].between(year - year_tolerance, year + year_tolerance, inclusive="both")
        & data["km_driven"].between(km_driven - km_tolerance, km_driven + km_tolerance, inclusive="both")
        & data["car_id"].astype(str).ne(selected_id)
    )

    matches = data.loc[mask].copy()
    if not matches.empty:
        matches["_year_gap"] = (matches["year"] - year).abs()
        matches["_km_gap"] = (matches["km_driven"] - km_driven).abs()
        matches = matches.sort_values(
            ["_year_gap", "_km_gap", "car_id"], kind="stable"
        ).drop(columns=["_year_gap", "_km_gap"])
    return matches.reset_index(drop=True)


def assess_price(
    asking_price: float,
    comparable_prices: pd.Series | list[float],
    minimum_comparables: int = 3,
    threshold_percent: float = 10.0,
) -> dict[str, Any]:
    """Calculate median and deterministic verdict using the assignment's ±10% rule."""
    prices = pd.to_numeric(pd.Series(comparable_prices), errors="coerce").dropna()
    count = int(len(prices))

    if count < minimum_comparables:
        return {
            "verdict": "Not enough data",
            "comparable_count": count,
            "median_price": None,
            "deviation_percent": None,
            "difference_lakhs": None,
            "threshold_percent": threshold_percent,
        }

    median_price = float(prices.median())
    if median_price <= 0:
        return {
            "verdict": "Not enough data",
            "comparable_count": count,
            "median_price": None,
            "deviation_percent": None,
            "difference_lakhs": None,
            "threshold_percent": threshold_percent,
        }

    asking_price = float(asking_price)
    deviation = ((asking_price - median_price) / median_price) * 100.0
    difference = asking_price - median_price

    if deviation > threshold_percent:
        verdict = "High"
    elif deviation < -threshold_percent:
        verdict = "Low"
    else:
        verdict = "Fair"

    return {
        "verdict": verdict,
        "comparable_count": count,
        "median_price": median_price,
        "deviation_percent": deviation,
        "difference_lakhs": difference,
        "threshold_percent": threshold_percent,
    }
