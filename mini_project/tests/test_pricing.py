import unittest

import pandas as pd

from pricing import (
    DatasetValidationError,
    assess_price,
    find_comparables,
    validate_dataset,
)


def make_row(car_id, year=2021, km=30000, price=6.0, brand="Hyundai", model="i20"):
    return {
        "car_id": car_id,
        "brand": brand,
        "model": model,
        "year": year,
        "km_driven": km,
        "fuel": "Petrol",
        "owners": 1,
        "price_lakhs": price,
    }


class PricingTests(unittest.TestCase):
    def test_01_fair_price_inside_threshold(self):
        result = assess_price(105.0, [100.0, 100.0, 100.0])
        self.assertEqual(result["verdict"], "Fair")

    def test_02_high_price_above_threshold(self):
        result = assess_price(111.0, [100.0, 100.0, 100.0])
        self.assertEqual(result["verdict"], "High")

    def test_03_low_price_below_threshold(self):
        result = assess_price(89.0, [100.0, 100.0, 100.0])
        self.assertEqual(result["verdict"], "Low")

    def test_04_exactly_ten_percent_above_is_fair(self):
        result = assess_price(110.0, [100.0, 100.0, 100.0])
        self.assertEqual(result["verdict"], "Fair")

    def test_05_exactly_ten_percent_below_is_fair(self):
        result = assess_price(90.0, [100.0, 100.0, 100.0])
        self.assertEqual(result["verdict"], "Fair")

    def test_06_two_comparables_returns_not_enough_data(self):
        result = assess_price(6.0, [5.8, 6.1])
        self.assertEqual(result["verdict"], "Not enough data")
        self.assertIsNone(result["median_price"])

    def test_07_zero_km_selected_car_is_supported(self):
        df = pd.DataFrame([
            make_row("CAR001", km=0),
            make_row("CAR002", km=5000),
            make_row("CAR003", km=12000),
            make_row("CAR004", km=18000),
        ])
        matches = find_comparables(df, df.iloc[0])
        self.assertEqual(set(matches["car_id"]), {"CAR002", "CAR003", "CAR004"})

    def test_08_year_and_km_tolerance_boundaries_are_inclusive(self):
        df = pd.DataFrame([
            make_row("SELECT", year=2021, km=30000),
            make_row("YEAR_EDGE", year=2019, km=30000),
            make_row("KM_EDGE", year=2021, km=50000),
            make_row("OUTSIDE_YEAR", year=2018, km=30000),
            make_row("OUTSIDE_KM", year=2021, km=50001),
        ])
        matches = find_comparables(df, df.iloc[0])
        self.assertEqual(set(matches["car_id"]), {"YEAR_EDGE", "KM_EDGE"})

    def test_09_selected_car_is_excluded_from_its_comparables(self):
        df = pd.DataFrame([
            make_row("SELECT"),
            make_row("OTHER1", price=5.8),
            make_row("OTHER2", price=6.1),
            make_row("OTHER3", price=6.2),
        ])
        matches = find_comparables(df, df.iloc[0])
        self.assertNotIn("SELECT", set(matches["car_id"]))
        self.assertEqual(len(matches), 3)

    def test_10_same_model_from_different_brand_is_not_compared(self):
        df = pd.DataFrame([
            make_row("SELECT", brand="Hyundai", model="i20"),
            make_row("SAME", brand="Hyundai", model="i20"),
            make_row("OTHER_BRAND", brand="Tata", model="i20"),
        ])
        matches = find_comparables(df, df.iloc[0])
        self.assertEqual(set(matches["car_id"]), {"SAME"})

    def test_11_duplicate_car_ids_are_rejected(self):
        df = pd.DataFrame([make_row("DUP"), make_row("DUP")])
        with self.assertRaises(DatasetValidationError):
            validate_dataset(df)

    def test_12_missing_required_column_is_rejected(self):
        df = pd.DataFrame([make_row("CAR001")]).drop(columns=["fuel"])
        with self.assertRaises(DatasetValidationError):
            validate_dataset(df)


if __name__ == "__main__":
    unittest.main(verbosity=2)
