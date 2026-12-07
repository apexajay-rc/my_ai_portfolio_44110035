<<<<<<< HEAD
# Used Car Price Insight Assistant (AI-27)

A Streamlit application that helps a buyer assess a used car's asking price against comparable records in a supplied dataset. Pandas selects comparable cars and calculates the median; a deterministic Python rule assigns the verdict; Groq generates an explanation, a fuel/age-oriented pre-purchase checklist, and three negotiation points.

> **Important:** The included dataset is synthetic and is for demonstrating the application only. It is not a source of real market valuations or current vehicle listings.

## 1. Problem statement

A buyer may not know whether a seller's asking price is reasonable. The application provides a transparent comparison against similar records and explains the result. It is an estimate based on the supplied data, not a professional valuation or a vehicle-condition report.

## 2. Dataset and source

The AI-27 problem statement specifies a CSV with at least 150 records and these columns:

`car_id`, `brand`, `model`, `year`, `km_driven`, `fuel`, `owners`, `price_lakhs`.

- `data/used_car_dataset_100.json`: the original 100-record JSON dataset supplied earlier, preserved unchanged.
- `data/used_cars.csv`: 150-record CSV used by the application. It preserves the original 100 records and appends 50 supplementary synthetic records (`CAR101`–`CAR150`).
- `data/used_cars_150.json`: the combined 150-record JSON dataset.
- `data/DATASET_PROVENANCE.md`: provenance and limitations.

All records are synthetic. The supplementary records are clustered across selected models to make comparable-car matching testable. They must not be represented as real listings or market evidence.

Regenerate the combined CSV/JSON using:

```bash
python generate_data.py
```

## 3. Technology stack

- Python
- Streamlit for the user interface and application runtime
- Pandas for validation, filtering, comparable selection and statistics
- Groq API for natural-language explanations and suggestions
- `python-dotenv` for optional local `.env` loading
- GitHub and Streamlit Community Cloud for version control and deployment

## 4. Architecture and AI workflow

```text
User uploads CSV or uses bundled sample
                 |
                 v
       Streamlit + Pandas
       Validate required schema
                 |
                 v
       User selects a car
                 |
                 v
       Pandas selects comparables
       Same brand + model
       Year within +/- 2 years
       Mileage within +/- 20,000 km
       Exclude selected car itself
                 |
                 v
       Python pricing rule
       Require at least 3 comparables
       Calculate comparable median
       Apply +/- 10% threshold
                 |
          +------+------+
          |             |
          v             v
       Streamlit       Groq API
       Verdict,        Explain the already-computed verdict
       table, chart    Checklist + 3 negotiation points
          |             |
          +------+------+
                 v
       Final results and responsible-AI note
```

### Pricing rule

Let `P` be the selected car's asking price and `M` be the median price of the comparable cars.

`deviation_percent = ((P - M) / M) * 100`

- `High` when deviation is greater than +10%.
- `Low` when deviation is less than -10%.
- `Fair` when deviation is between -10% and +10%, inclusive.
- `Not enough data` when fewer than 3 comparables are available.

The Python result is authoritative. Groq does not select comparables, calculate counts/medians, or change the verdict.

## 5. Project structure

```text
used-car-price-insight-project/
├── app.py
├── pricing.py
├── generate_data.py
├── requirements.txt
├── README.md
├── test-log.md
├── .env.example
├── .gitignore
├── .devcontainer/
│   └── devcontainer.json
├── data/
│   ├── used_car_dataset_100.json
│   ├── used_cars.csv
│   ├── used_cars_150.json
│   └── DATASET_PROVENANCE.md
├── prompts/
│   └── prompts.md
├── tests/
│   └── test_pricing.py
└── .streamlit/
    ├── config.toml
    └── secrets.toml.example
```

## 6. Run locally

Python 3.10 or newer is recommended.

### Windows Command Prompt

```cmd
python -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
streamlit run app.py
```

### PowerShell without activating the environment

If PowerShell blocks `Activate.ps1`, run the environment's Python directly:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run app.py
```

### GitHub Codespaces

1. Create a GitHub repository and upload/push this project folder.
2. Open the repository in GitHub Codespaces.
3. The included `.devcontainer/devcontainer.json` installs the dependencies and forwards port 8501.
4. In the Codespaces terminal, run `streamlit run app.py`.
5. Open the forwarded port 8501 link.

## 7. Configure Groq API

The application works without a Groq key for dataset validation, comparable selection, median calculation, verdicts, tables and chart. The AI insights button requires a key. The app reads Streamlit secrets first, then an environment variable; it also loads a local `.env` file when present.

### Local configuration (recommended: Streamlit secrets)

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
2. Replace the placeholder with your own key:

```toml
GROQ_API_KEY = "your_real_key"
GROQ_MODEL = "openai/gpt-oss-20b"
```

The model is set to the model specified by the supplied student guide. If your Groq account no longer makes that model available, set `GROQ_MODEL` to a model currently available in your Groq console. Alternatively, copy `.env.example` to `.env` and fill in the key and model there.

### Streamlit Community Cloud

1. Push the project to GitHub.
2. Create an app at <https://share.streamlit.io/> and select this repository and `app.py`.
3. Open the app's **Settings → Secrets**.
4. Add the same TOML key/value entries shown above.
5. Save and redeploy.

Never commit `.streamlit/secrets.toml`, `.env`, or a real API key. The `.gitignore` file excludes them.

## 8. Testing

Install the requirements and run:

```bash
python -m unittest discover -s tests -v
```

The automated tests cover Fair/High/Low thresholds, exact ±10% boundaries, insufficient comparables, 0-km handling, inclusive year/mileage boundaries, excluding the selected car, and brand/model matching. See `test-log.md` for manual UI/API checks and the prompt improvement re-test.

Do not mark manual UI or Groq tests as passed until you have run them in your own app environment.

## 9. Prompts and model

The system and user prompt design is documented in `prompts/prompts.md`. The configured default model is `openai/gpt-oss-20b` through the Groq API, matching the supplied student guide. The model name can be overridden with `GROQ_MODEL`.

## 10. Responsible AI checks

- Clearly state that the result is an estimate, not a valuation.
- Do not claim the vehicle's condition; the dataset does not provide condition evidence.
- Show the actual comparable records and count used for the median.
- Never issue a Fair/High/Low verdict when fewer than three comparables exist.
- Send only the selected car, the computed assessment, and a maximum of 12 comparable rows to Groq, not the whole CSV.
- Keep API keys in secrets, never in source code or Git history.
- Synthetic data is labelled and not represented as real market data.

## 11. Live app link

Add your deployed Streamlit Community Cloud URL here after deployment:

`[Paste your deployed app URL here]`

## 12. Submission checklist

- [x] `data/used_cars.csv` has 150 records and the eight required columns.
- [x] `app.py` implements Streamlit UI, CSV upload, preview, comparable table, chart and verdict.
- [x] Pandas performs comparison filtering and all pricing statistics.
- [x] The Python pricing rule enforces the ±10% threshold and minimum of three comparables.
- [x] Groq integration is configured to use the guide's model by default and reads secrets securely.
- [x] Prompt documentation is included.
- [x] Automated pricing tests are included.
- [ ] Run and record the manual UI/API tests in `test-log.md`.
- [ ] Add your GitHub repository URL and deployed Streamlit URL.
=======
# my_ai_portfolio_44110003
>>>>>>> 61d36533c7a237b4eea8587878393d3fe9a58b00
