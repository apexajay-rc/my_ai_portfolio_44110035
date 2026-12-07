# Dataset provenance and limitations

- `used_car_dataset_100.json` is the 100-record JSON dataset previously supplied for this project. Its records and values are preserved in the final dataset.
- `generate_data.py` appends 50 additional illustrative synthetic records (`CAR101`–`CAR150`) so `used_cars.csv` meets the AI-27 assignment's minimum of 150 records.
- `used_cars.csv` is the application input file required by the AI-27 problem statement.
- `used_cars_150.json` is the combined 150-record JSON version for traceability.
- All records are synthetic. They are not current listings, verified transactions, market quotations, or evidence of actual used-car prices.
- The additional records are intentionally grouped across several models to provide examples for the comparable-car filtering workflow. This makes the dataset useful for software testing, not for real purchase decisions.
- Prices are expressed in Indian rupees lakhs (`price_lakhs`). Kilometres are stored as whole numbers.

Before relying on this application for real purchasing decisions, replace or supplement the synthetic dataset with a properly licensed and sourced dataset, then clean and validate it.
