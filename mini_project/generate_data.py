"""Build the assignment CSV from the original 100-record JSON dataset.

The original records are retained unchanged. This script appends 50 clearly
synthetic records so the assignment's 150-row minimum is satisfied.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
SOURCE_JSON = DATA_DIR / "used_car_dataset_100.json"
OUTPUT_JSON = DATA_DIR / "used_cars_150.json"
OUTPUT_CSV = DATA_DIR / "used_cars.csv"

REQUIRED_COLUMNS = [
    "car_id", "brand", "model", "year", "km_driven", "fuel", "owners", "price_lakhs"
]

# 50 supplementary records, grouped deliberately to make comparable-car
# searches possible. All values are illustrative synthetic data, not listings.
SUPPLEMENTAL: list[dict[str, Any]] = [
    # Hyundai i20 (8)
    *[
        {"brand": "Hyundai", "model": "i20", "year": y, "km_driven": km, "fuel": "Petrol", "owners": owner, "price_lakhs": price}
        for y, km, owner, price in [
            (2020, 24000, 1, 6.10), (2021, 28000, 1, 6.45),
            (2022, 22000, 1, 7.05), (2020, 35000, 2, 5.75),
            (2021, 39000, 1, 6.15), (2022, 31000, 1, 6.80),
            (2020, 44000, 2, 5.50), (2021, 33000, 1, 6.30),
        ]
    ],
    # Maruti Suzuki Swift (6)
    *[
        {"brand": "Maruti Suzuki", "model": "Swift", "year": y, "km_driven": km, "fuel": fuel, "owners": owner, "price_lakhs": price}
        for y, km, fuel, owner, price in [
            (2020, 21000, "Petrol", 1, 5.20), (2021, 27000, "Petrol", 1, 5.55),
            (2022, 19000, "Petrol", 1, 6.05), (2020, 36000, "CNG", 2, 4.95),
            (2021, 41000, "Petrol", 1, 5.15), (2022, 32000, "Petrol", 1, 5.75),
        ]
    ],
    # Tata Nexon (6)
    *[
        {"brand": "Tata", "model": "Nexon", "year": y, "km_driven": km, "fuel": fuel, "owners": owner, "price_lakhs": price}
        for y, km, fuel, owner, price in [
            (2020, 23000, "Petrol", 1, 7.10), (2021, 29000, "Petrol", 1, 7.55),
            (2022, 21000, "Diesel", 1, 8.25), (2020, 37000, "Diesel", 2, 6.65),
            (2021, 42000, "Petrol", 1, 7.05), (2022, 33000, "Petrol", 1, 7.95),
        ]
    ],
    # Honda City (5)
    *[
        {"brand": "Honda", "model": "City", "year": y, "km_driven": km, "fuel": "Petrol", "owners": owner, "price_lakhs": price}
        for y, km, owner, price in [
            (2020, 22000, 1, 8.35), (2021, 29000, 1, 9.05),
            (2022, 25000, 1, 9.55), (2020, 41000, 2, 7.65),
            (2021, 38000, 1, 8.45),
        ]
    ],
    # Hyundai Creta (5)
    *[
        {"brand": "Hyundai", "model": "Creta", "year": y, "km_driven": km, "fuel": fuel, "owners": owner, "price_lakhs": price}
        for y, km, fuel, owner, price in [
            (2020, 24000, "Petrol", 1, 10.25), (2021, 30000, "Diesel", 1, 11.20),
            (2022, 26000, "Petrol", 1, 12.10), (2020, 43000, "Diesel", 2, 9.45),
            (2021, 39000, "Petrol", 1, 10.35),
        ]
    ],
    # Kia Seltos (5)
    *[
        {"brand": "Kia", "model": "Seltos", "year": y, "km_driven": km, "fuel": fuel, "owners": owner, "price_lakhs": price}
        for y, km, fuel, owner, price in [
            (2020, 23000, "Petrol", 1, 10.10), (2021, 28000, "Diesel", 1, 11.10),
            (2022, 24000, "Petrol", 1, 12.00), (2020, 42000, "Diesel", 2, 9.35),
            (2021, 37000, "Petrol", 1, 10.45),
        ]
    ],
    # Maruti Suzuki Brezza (5)
    *[
        {"brand": "Maruti Suzuki", "model": "Brezza", "year": y, "km_driven": km, "fuel": fuel, "owners": owner, "price_lakhs": price}
        for y, km, fuel, owner, price in [
            (2020, 22000, "Petrol", 1, 7.10), (2021, 29000, "Petrol", 1, 7.55),
            (2022, 24000, "Petrol", 1, 8.05), (2020, 41000, "Diesel", 2, 6.55),
            (2021, 38000, "Petrol", 1, 7.15),
        ]
    ],
    # Toyota Glanza (4)
    *[
        {"brand": "Toyota", "model": "Glanza", "year": y, "km_driven": km, "fuel": "Petrol", "owners": owner, "price_lakhs": price}
        for y, km, owner, price in [
            (2020, 21000, 1, 6.20), (2021, 28000, 1, 6.65),
            (2022, 23000, 1, 7.10), (2021, 39000, 2, 6.05),
        ]
    ],
    # Renault Kwid (3)
    *[
        {"brand": "Renault", "model": "Kwid", "year": y, "km_driven": km, "fuel": "Petrol", "owners": owner, "price_lakhs": price}
        for y, km, owner, price in [
            (2020, 20000, 1, 3.35), (2021, 26000, 1, 3.65), (2022, 22000, 1, 4.05),
        ]
    ],
    # Tata Tiago (3), including the required 0-km edge case.
    *[
        {"brand": "Tata", "model": "Tiago", "year": y, "km_driven": km, "fuel": "Petrol", "owners": owner, "price_lakhs": price}
        for y, km, owner, price in [
            (2021, 0, 1, 5.05), (2021, 5000, 1, 5.15), (2022, 12000, 1, 5.45),
        ]
    ],
]


def main() -> None:
    if not SOURCE_JSON.exists():
        raise FileNotFoundError(f"Missing source dataset: {SOURCE_JSON}")

    with SOURCE_JSON.open("r", encoding="utf-8") as handle:
        original = json.load(handle)
    if not isinstance(original, list):
        raise ValueError("Source JSON must contain a list of car records.")

    # Preserve the first 100 records as supplied; append only new records.
    original_ids = {str(row.get("car_id", "")) for row in original}
    if len(original) != 100:
        raise ValueError(f"Expected the supplied 100-record dataset, found {len(original)} records.")
    if len(SUPPLEMENTAL) != 50:
        raise ValueError(f"Expected 50 supplemental records, found {len(SUPPLEMENTAL)}.")

    additions = []
    for index, record in enumerate(SUPPLEMENTAL, start=101):
        additions.append({"car_id": f"CAR{index:03d}", **record})

    dataset = original + additions
    df = pd.DataFrame(dataset, columns=REQUIRED_COLUMNS)

    # Fail early if the generated data does not meet the assignment schema.
    if df["car_id"].duplicated().any():
        duplicates = df.loc[df["car_id"].duplicated(), "car_id"].tolist()
        raise ValueError(f"Duplicate car IDs found: {duplicates}")
    if set(df["fuel"].dropna().unique()) - {"Petrol", "Diesel", "CNG", "EV"}:
        raise ValueError("Unexpected fuel category found.")

    OUTPUT_JSON.write_text(json.dumps(dataset, indent=2, ensure_ascii=False), encoding="utf-8")
    df.to_csv(OUTPUT_CSV, index=False)

    print(f"Created {len(df)} records")
    print(f"CSV: {OUTPUT_CSV.relative_to(ROOT)}")
    print(f"JSON: {OUTPUT_JSON.relative_to(ROOT)}")
    print(f"Original records preserved: {len(original)}")
    print(f"Supplemental synthetic records added: {len(additions)}")


if __name__ == "__main__":
    main()
