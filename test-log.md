# Test Log — Used Car Price Insight Assistant

## Automated core-logic tests

The following tests exercise the deterministic Python/Pandas logic in `pricing.py`. They are suitable for repeatable regression testing and do not require a Groq API key. **Execution in the build environment: 12 tests passed, 0 failed** using `python -m unittest discover -s tests -v`. The ten assignment cases below are covered by the automated suite; two additional validation tests are included.

| Test # | Test input / scenario | Expected result | Actual result | Status |
|---|---|---|---|---|
| 1 | Asking price 5% above a median of 100 with 3 comparables | Fair | Fair (automated unit test passed) | Pass |
| 2 | Asking price 11% above a median of 100 with 3 comparables | High | High (automated unit test passed) | Pass |
| 3 | Asking price 11% below a median of 100 with 3 comparables | Low | Low (automated unit test passed) | Pass |
| 4 | Asking price exactly 10% above median | Fair (inclusive boundary) | Fair (automated unit test passed) | Pass |
| 5 | Asking price exactly 10% below median | Fair (inclusive boundary) | Fair (automated unit test passed) | Pass |
| 6 | Only 2 comparable rows | Not enough data; no median verdict | Not enough data (automated unit test passed) | Pass |
| 7 | Selected car has 0 km driven | Filter handles zero mileage without error | 0-km case returned the expected comparable rows (automated unit test passed) | Pass |
| 8 | Year difference exactly 2 years and mileage difference exactly 20,000 km | Both boundary records included | Both boundary records included (automated unit test passed) | Pass |
| 9 | Selected car is in the source dataset | Selected car excluded from its own comparables | Selected car excluded; 3 other rows remained (automated unit test passed) | Pass |
| 10 | Same model name but a different brand | Different-brand record excluded | Different-brand row excluded (automated unit test passed) | Pass |

## Manual application tests still required

After running `streamlit run app.py`, verify these end-to-end behaviours and fill in Actual result / Pass-Fail:

1. Upload the bundled `data/used_cars.csv` and confirm the preview loads.
2. Upload a CSV with a required column removed and confirm a clear validation error.
3. Upload an empty or malformed CSV and confirm a clear error.
4. Select a record with fewer than 3 comparables and confirm the UI displays `Not enough data`.
5. Configure a valid Groq key and confirm the AI explanation, checklist and exactly three negotiation points render.
6. Temporarily use an invalid API key and confirm a readable API error is displayed.
7. Confirm the AI explanation does not change the Python verdict.

## Prompt improvement and re-test

Prompt improvement made: explicitly require the model to treat the Python verdict as authoritative, avoid claims about unseen vehicle condition, and use verification/documentation/inspection-based negotiation points when there are fewer than three comparables.

Re-test this prompt with a configured Groq API key. Record the actual before/after responses here. Do not claim that the prompt improved the result unless the re-test demonstrates it.
