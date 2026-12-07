from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from pricing import (
    REQUIRED_COLUMNS,
    DatasetValidationError,
    assess_price,
    find_comparables,
    validate_dataset,
)

ROOT = Path(__file__).resolve().parent
DEFAULT_CSV = ROOT / "data" / "used_cars.csv"
PROMPT_FILE = ROOT / "prompts" / "prompts.md"
load_dotenv(ROOT / ".env", override=False)
DEFAULT_MODEL = "openai/gpt-oss-20b"

st.set_page_config(
    page_title="Used Car Price Insight Assistant",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)


def read_secret(name: str, default: str | None = None) -> str | None:
    """Read a setting from Streamlit secrets first, then environment variables."""
    try:
        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        # A missing local secrets.toml is normal during first-time setup.
        pass
    return os.getenv(name, default)


def load_system_prompt() -> str:
    """Load the system prompt from the prompts directory."""
    if not PROMPT_FILE.exists():
        raise FileNotFoundError("prompts/prompts.md is missing from the project.")
    text = PROMPT_FILE.read_text(encoding="utf-8")
    marker = "## 1. System prompt: explain an already-computed price assessment"
    section = text.split(marker, 1)[-1]
    if "```text" not in section:
        raise ValueError("Could not find the system prompt in prompts/prompts.md")
    return section.split("```text", 1)[1].split("```", 1)[0].strip()


def build_ai_payload(
    selected: pd.Series,
    assessment: dict[str, Any],
    comparables: pd.DataFrame,
) -> dict[str, Any]:
    """Create a small, purpose-limited payload; never send the whole dataset."""
    selected_fields = [
        "car_id", "brand", "model", "year", "km_driven", "fuel", "owners", "price_lakhs"
    ]
    comparable_fields = [
        "car_id", "brand", "model", "year", "km_driven", "fuel", "owners", "price_lakhs"
    ]
    selected_data = {key: selected[key].item() if hasattr(selected[key], "item") else selected[key]
                     for key in selected_fields}
    rows = comparables.loc[:, comparable_fields].head(12).to_dict(orient="records")
    # Convert NumPy scalar values into native JSON values.
    rows_json = json.loads(json.dumps(rows, default=lambda value: value.item() if hasattr(value, "item") else str(value)))
    selected_json = json.loads(json.dumps(selected_data, default=lambda value: value.item() if hasattr(value, "item") else str(value)))
    return {
        "selected_car": selected_json,
        "assessment": assessment,
        "comparable_vehicles": rows_json,
        "comparable_rows_sent": len(rows_json),
        "comparable_rows_available": len(comparables),
    }


def parse_ai_json(content: str) -> dict[str, Any]:
    """Parse and minimally validate the structured Groq response."""
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").strip()
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The AI response did not contain a JSON object.")
    data = json.loads(cleaned[start:end + 1])
    required = {"price_explanation", "pre_purchase_checklist", "negotiation_points"}
    if not isinstance(data, dict) or not required.issubset(data):
        raise ValueError("The AI response is missing one or more required fields.")
    if not isinstance(data["price_explanation"], str):
        raise ValueError("AI price_explanation must be text.")
    if not isinstance(data["pre_purchase_checklist"], list):
        raise ValueError("AI pre_purchase_checklist must be a list.")
    if not isinstance(data["negotiation_points"], list):
        raise ValueError("AI negotiation_points must be a list.")
    data["pre_purchase_checklist"] = [str(item) for item in data["pre_purchase_checklist"]]
    data["negotiation_points"] = [str(item) for item in data["negotiation_points"]][:3]
    if len(data["negotiation_points"]) != 3:
        raise ValueError("The AI response must contain exactly three negotiation points.")
    if not data["pre_purchase_checklist"]:
        raise ValueError("The AI response returned an empty inspection checklist.")
    return data


def generate_ai_insights(payload: dict[str, Any]) -> dict[str, Any]:
    api_key = read_secret("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Groq API key is not configured. Add GROQ_API_KEY to .streamlit/secrets.toml "
            "locally or to Streamlit Cloud App Secrets."
        )

    model = read_secret("GROQ_MODEL", DEFAULT_MODEL) or DEFAULT_MODEL
    system_prompt = load_system_prompt()
    user_prompt = (
        "Explain this used-car price assessment.\n\n"
        "Selected vehicle:\n"
        f"{json.dumps(payload['selected_car'], indent=2)}\n\n"
        "Python-computed assessment (authoritative):\n"
        f"{json.dumps(payload['assessment'], indent=2)}\n\n"
        "Comparable vehicles selected by Pandas (maximum 12 rows):\n"
        f"{json.dumps(payload['comparable_vehicles'], indent=2)}\n\n"
        "Return only the required JSON object. Do not change the verdict."
    )

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )
    content = response.choices[0].message.content or ""
    return parse_ai_json(content)


@st.cache_data(show_spinner=False)
def load_bundled_csv(path: str, modified_time: float) -> pd.DataFrame:
    # modified_time participates in the cache key so replacing the sample CSV
    # during development refreshes the cached contents.
    del modified_time
    return pd.read_csv(path)


def format_car(row: pd.Series) -> str:
    return (
        f"{row['car_id']} — {row['brand']} {row['model']} "
        f"({int(row['year'])}, {int(row['km_driven']):,} km)"
    )


# ------------------------------- Page header -------------------------------
st.title("Used Car Price Insight Assistant")
st.caption(
    "Compare a seller's asking price with similar cars in the supplied dataset, "
    "then use AI to explain the result and prepare inspection and negotiation points."
)

with st.sidebar:
    st.header("Project controls")
    st.markdown("**Dataset source**")
    st.write("Upload your own CSV, or use the included sample dataset automatically.")
    st.divider()
    st.markdown("**Comparison rules**")
    st.write("Same brand and model")
    st.write("Manufacturing year: ±2 years")
    st.write("Kilometres driven: ±20,000 km")
    st.write("Minimum comparables: 3")
    st.write("Fair range: within ±10% of median")
    st.divider()
    st.caption("The verdict is calculated in Python using Pandas. Groq only explains it.")

uploaded_file = st.file_uploader("Upload used_cars.csv (optional)", type=["csv"])

try:
    if uploaded_file is not None:
        raw_df = pd.read_csv(uploaded_file)
        dataset_source = f"Uploaded file: {uploaded_file.name}"
    else:
        if not DEFAULT_CSV.exists():
            st.error("The bundled data/used_cars.csv file was not found.")
            st.stop()
        raw_df = load_bundled_csv(str(DEFAULT_CSV), DEFAULT_CSV.stat().st_mtime)
        dataset_source = "Bundled sample dataset: data/used_cars.csv"

    df = validate_dataset(raw_df)
except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
    st.error(f"Could not read this CSV: {exc}")
    st.stop()
except DatasetValidationError as exc:
    st.error(f"Dataset validation failed: {exc}")
    st.info("Required columns: " + ", ".join(REQUIRED_COLUMNS))
    st.stop()
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

if len(df) < 150:
    st.warning(
        f"This dataset contains {len(df)} records. The AI-27 assignment specifies "
        "a minimum of 150 records. The application can still run, but add more rows "
        "before final submission."
    )
else:
    st.success(f"Dataset loaded and validated: {len(df):,} records.")

st.caption(dataset_source)
with st.expander("Preview dataset", expanded=False):
    st.dataframe(df.head(25), use_container_width=True, hide_index=True)
    st.download_button(
        "Download validated dataset as CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="used_cars_validated.csv",
        mime="text/csv",
    )

st.divider()
st.subheader("1. Select a vehicle")
selected_index = st.selectbox(
    "Choose the car listing you want to evaluate",
    options=list(df.index),
    format_func=lambda index: format_car(df.loc[index]),
)
selected = df.loc[selected_index]

metric_columns = st.columns(4)
metric_columns[0].metric("Asking price", f"₹{selected['price_lakhs']:.2f} lakh")
metric_columns[1].metric("Manufacturing year", f"{int(selected['year'])}")
metric_columns[2].metric("Kilometres driven", f"{int(selected['km_driven']):,} km")
metric_columns[3].metric("Previous owners", f"{int(selected['owners'])}")

comparables = find_comparables(df, selected)
assessment = assess_price(selected["price_lakhs"], comparables["price_lakhs"])

st.divider()
st.subheader("2. Comparable vehicles")
st.write(
    f"Pandas found **{len(comparables)}** comparable vehicle(s) using the "
    "same-brand/model, ±2-year and ±20,000-km rules. The selected car is excluded."
)

if comparables.empty:
    st.info("No comparable vehicles match the selected car and comparison rules.")
else:
    st.dataframe(
        comparables[REQUIRED_COLUMNS],
        use_container_width=True,
        hide_index=True,
    )

st.divider()
st.subheader("3. Rule-based price assessment")
if assessment["verdict"] == "Not enough data":
    st.warning(
        f"Not enough data — only {assessment['comparable_count']} comparable(s) were found. "
        "At least three are required. No Fair / High / Low verdict has been assigned."
    )
    left, right = st.columns(2)
    left.metric("Comparable count", assessment["comparable_count"])
    right.metric("Comparable median", "Unavailable")
else:
    verdict = assessment["verdict"]
    median = assessment["median_price"]
    deviation = assessment["deviation_percent"]
    left, middle, right = st.columns(3)
    left.metric("Comparable median", f"₹{median:.2f} lakh")
    middle.metric("Price difference", f"₹{assessment['difference_lakhs']:+.2f} lakh")
    right.metric("Deviation from median", f"{deviation:+.2f}%")

    if verdict == "Fair":
        st.success("PRICE VERDICT: FAIR")
    elif verdict == "High":
        st.error("PRICE VERDICT: HIGH")
    else:
        st.info("PRICE VERDICT: LOW")

    st.caption(
        f"Python rule: Fair when the asking price is within ±{assessment['threshold_percent']:.0f}% "
        "of the comparable median; High above +10%; Low below −10%."
    )

# Price position chart: rows are the selected listing and each comparable vehicle.
chart_rows = [{
    "Vehicle": f"Selected {selected['car_id']}",
    "Price (₹ lakh)": float(selected["price_lakhs"]),
    "Type": "Selected car",
}]
for _, row in comparables.iterrows():
    chart_rows.append({
        "Vehicle": str(row["car_id"]),
        "Price (₹ lakh)": float(row["price_lakhs"]),
        "Type": "Comparable",
    })
chart_df = pd.DataFrame(chart_rows).set_index("Vehicle")
with st.expander("Price position chart", expanded=True):
    st.bar_chart(chart_df[["Price (₹ lakh)"]], use_container_width=True)
    if assessment["median_price"] is not None:
        st.caption(f"Comparable median reference: ₹{assessment['median_price']:.2f} lakh")
    else:
        st.caption("Median reference is withheld because fewer than three comparables were found.")

st.divider()
st.subheader("4. AI-generated buying insights")
st.write(
    "Groq receives only the selected car, the Python-computed assessment, and up to "
    "12 comparable rows. It does not calculate or change the verdict."
)

current_car_id = str(selected["car_id"])
if st.session_state.get("ai_car_id") != current_car_id:
    st.session_state.pop("ai_insights", None)
    st.session_state["ai_car_id"] = current_car_id

if st.button("Generate AI explanation, checklist and negotiation points", type="primary"):
    try:
        payload = build_ai_payload(selected, assessment, comparables)
        with st.spinner("Generating insights with Groq..."):
            st.session_state["ai_insights"] = generate_ai_insights(payload)
            st.session_state["ai_car_id"] = current_car_id
    except json.JSONDecodeError:
        st.error("Groq returned invalid JSON. Please try again.")
    except Exception as exc:
        st.error(f"Could not generate AI insights: {exc}")

insights = st.session_state.get("ai_insights")
if insights and st.session_state.get("ai_car_id") == current_car_id:
    st.markdown("**Price explanation**")
    st.write(insights["price_explanation"])
    ai_left, ai_right = st.columns(2)
    with ai_left:
        st.markdown("**Pre-purchase checklist**")
        for item in insights["pre_purchase_checklist"]:
            st.markdown(f"- {item}")
    with ai_right:
        st.markdown("**Three negotiation points**")
        for index, item in enumerate(insights["negotiation_points"], start=1):
            st.markdown(f"{index}. {item}")
else:
    st.info("Configure GROQ_API_KEY, then click the button to generate AI insights. The pricing verdict works without the API key.")

st.divider()
st.caption(
    "Responsible AI: This result is an estimate based only on the supplied dataset. "
    "It is not a professional valuation or a verified transaction price. The dataset "
    "does not describe the car's actual condition. Arrange an independent inspection "
    "and verify documents before purchasing."
)
