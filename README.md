# Used Car Price Insight Assistant

## 1. Title

**Used Car Price Insight Assistant**

**Assignment ID:** AI-27

**Domain:** Generative AI / Full-Stack Application Development

**Technology Stack:** Python, Streamlit, Pandas, Groq API

**AI Model:** `openai/gpt-oss-20b`

**Deployment Platform:** Streamlit Community Cloud

---

## 2. Problem Statement

Purchasing a used car involves considerable uncertainty, particularly when determining whether the seller's asking price is reasonable. Buyers often lack sufficient knowledge of prevailing prices for comparable vehicles, making it difficult to identify overpriced or competitively priced listings.

The asking price of a used car depends on several factors, including its brand, model, manufacturing year, kilometres driven, fuel type and ownership history. Comparing vehicles without considering these factors can lead to misleading price assessments.

The **Used Car Price Insight Assistant** addresses this problem by providing a data-driven assessment of a used car's asking price through comparison with similar vehicles available in a dataset.

The system identifies comparable vehicles, calculates their median asking price and classifies the selected vehicle's price as Fair, High or Low. Generative AI is subsequently used to explain the assessment, prepare a vehicle-specific pre-purchase checklist and suggest negotiation points.

The system aims to make used-car price comparisons more transparent and understandable for prospective buyers.

### Dataset Specifications

The application uses the following eight attributes:

| Column | Description |
| --- | --- |
| car_id | Unique vehicle identifier |
| brand | Manufacturer of the vehicle |
| model | Vehicle model |
| year | Manufacturing year |
| km_driven | Total kilometres driven |
| fuel | Petrol / Diesel / CNG / EV |
| owners | Number of previous owners |
| price_lakhs | Seller's asking price in lakhs |

The assignment requires a minimum of 150 records.

The project dataset contains 150 synthetic records. The original 100 records were retained, with 50 supplementary synthetic records added to satisfy the assignment requirement.

---

## 3. Solution

The proposed solution is a web-based application developed using Streamlit. It combines deterministic data processing with Generative AI to provide transparent used-car price assessments.

The application follows a **Pandas-first, AI-assisted architecture**. All numerical calculations and pricing decisions are performed using Python and Pandas, while Groq AI is responsible only for generating contextual explanations and recommendations.

### Core Functionalities

**1. Dataset Upload and Validation**

- Allows users to upload their own CSV dataset.
- Provides an option to use the included sample dataset.
- Validates the presence of all eight required columns.
- Displays a preview of the dataset.
- Handles empty, malformed and structurally invalid datasets.

**2. Comparable Vehicle Identification**

The application identifies comparable vehicles using the following conditions:

- Same brand and model.
- Manufacturing year within ±2 years of the selected vehicle.
- Kilometres driven within ±20,000 km of the selected vehicle.
- The selected vehicle itself is excluded from its comparable records.

**3. Median Price Calculation**

Pandas calculates the median asking price of the identified comparable vehicles.

A minimum of three comparable vehicles is required before generating a Fair, High or Low verdict.

**4. Rule-Based Price Assessment**

The system compares the selected vehicle's asking price with the median price of comparable vehicles.

Let:

- P = Selected vehicle's asking price.
- M = Median price of comparable vehicles.

Price deviation is calculated using:

D = ((P - M) / M) × 100

The decision rules are:

| Condition | Assessment |
| --- | --- |
| D > +10% | High |
| -10% ≤ D ≤ +10% | Fair |
| D < -10% | Low |
| Fewer than 3 comparables | Not enough data |

The verdict is determined entirely by Python. Groq is not allowed to calculate, override or change the verdict.

**5. AI-Generated Buying Insights**

Groq generates three forms of assistance:

- Price explanation: Explains why the selected vehicle received its pricing verdict.
- Pre-purchase checklist: Generates inspection suggestions based on fuel type and vehicle age.
- Negotiation points: Provides exactly three practical suggestions based on the available vehicle comparison data.

**6. Results and Visualisation**

The application displays:

- Selected vehicle information.
- Comparable vehicle records.
- Comparable median price.
- Price deviation.
- Fair / High / Low verdict.
- Price comparison chart.
- AI-generated explanation and recommendations.

### System Architecture

User → Streamlit Interface → Dataset Validation → Pandas Comparable Selection → Median Calculation → Python Pricing Rule → Groq AI Explanation → Results Display

The application separates numerical decision-making from natural-language generation to improve transparency and reduce the possibility of AI-generated pricing hallucinations.

---

## 4. Prompt / Workflows

### A. Application Workflow

**Step 1: Dataset Input**

The user uploads a CSV file or selects the bundled sample dataset.

**Step 2: Data Validation**

Pandas checks whether the uploaded dataset contains the required columns and valid data.

**Step 3: Vehicle Selection**

The user selects a vehicle from the available dataset.

**Step 4: Comparable Vehicle Identification**

Pandas filters the dataset using brand, model, manufacturing year and kilometres driven.

**Step 5: Pricing Assessment**

The application calculates the comparable median and applies the ±10% decision rule.

**Step 6: AI Processing**

The selected vehicle details, calculated assessment and a maximum of 12 comparable records are sent to Groq.

The complete CSV is never sent to the LLM.

**Step 7: AI Response**

Groq generates:

- Price explanation.
- Pre-purchase checklist.
- Three negotiation points.

**Step 8: Output Display**

Streamlit displays the pricing assessment, comparable vehicle table, chart and AI-generated insights.

### B. System Prompt

The following system prompt defines the responsibilities and restrictions of the AI component:

```
You are the explanation component of a Used Car
Price Insight Assistant.

The Python application has already selected comparable
vehicles, calculated statistics and decided the price
verdict.

Your responsibilities are:

1. Explain the provided pricing verdict.
2. Generate a pre-purchase inspection checklist.
3. Generate exactly three negotiation points.

Rules:

- Treat the supplied Python verdict as authoritative.
- Never change or independently calculate the verdict.
- Use only the supplied vehicle information.
- Do not invent market prices or vehicle specifications.
- Never claim that the vehicle is mechanically sound
  or defective.
- The dataset does not contain vehicle-condition
  information.
- Tailor the inspection checklist to fuel type and age.
- Provide exactly three practical negotiation points.
- If comparable data is insufficient, disclose the
  limitation.
- Return valid JSON without markdown fences.

Required JSON fields:

{
  "price_explanation": "string",
  "pre_purchase_checklist": ["string"],
  "negotiation_points": ["string", "string", "string"]
}
```

### C. User Prompt Template

```
Explain this used-car price assessment.

Selected vehicle:
{selected_car_json}

Python-computed assessment:
{assessment_json}

Comparable vehicles selected by Pandas:
{comparable_rows_json}

Return only the required JSON object.
Do not change the verdict.
```

### D. AI Response Processing

The application requests structured JSON output from the Groq API using JSON Schema.

The returned response is parsed and validated in Python before being displayed.

The required fields are:

- `price_explanation`
- `pre_purchase_checklist`
- `negotiation_points`

The API key is stored securely in Streamlit Community Cloud Secrets and is never hardcoded into the application.

### E. Technology Workflow

| Component | Technology | Responsibility |
| --- | --- | --- |
| Frontend | Streamlit | User interface and results |
| Backend logic | Python | Application processing |
| Data processing | Pandas | Filtering and calculations |
| AI integration | Groq API | Natural-language insights |
| Dataset | CSV / JSON | Vehicle information |
| Version control | GitHub | Source code management |
| Deployment | Streamlit Community Cloud | Application hosting |

---

## 5. Sample Inputs and Outputs

The following is an illustrative example demonstrating the expected application workflow. The values are sample data, not verified market prices or a captured live Groq response.

### A. Sample Vehicle Input

<img width="1249" height="677" alt="image 2" src="https://github.com/user-attachments/assets/536083d5-aeba-497e-abd4-dde81f19fd93" />
<img width="1258" height="383" alt="image 1" src="https://github.com/user-attachments/assets/19e1e653-9b80-493a-941d-49d70d2c49cc" />


| Attribute | Value |
| --- | --- |
| Car ID | CAR042 |
| Brand | Hyundai |
| Model | i20 |
| Manufacturing Year | 2020 |
| Kilometres Driven | 35,000 km |
| Fuel | Petrol |
| Owners | 1 |
| Asking Price | ₹6.50 lakh |

### B. Comparable Vehicle Records

| Car ID | Year | KM Driven | Asking Price |
| --- | --- | --- | --- |
| CAR043 | 2020 | 30,000 | ₹5.80 lakh |
| CAR044 | 2021 | 36,000 | ₹5.90 lakh |
| CAR045 | 2019 | 42,000 | ₹6.00 lakh |
| CAR046 | 2021 | 28,000 | ₹6.10 lakh |
| CAR047 | 2020 | 40,000 | ₹6.20 lakh |

<img width="1249" height="677" alt="image 2" src="https://github.com/user-attachments/assets/43fe7143-64d5-45c4-99dd-f860674af09b" />

### C. Pricing Calculation

Comparable median:

M = ₹6.00 lakh

Selected vehicle asking price:

P = ₹6.50 lakh

Price deviation:

D = ((6.50 - 6.00) / 6.00) × 100

D = 8.33%

Since the deviation falls within the ±10% threshold, the application classifies the asking price as **FAIR**.

<img width="1199" height="555" alt="image 3" src="https://github.com/user-attachments/assets/fef27d9d-da5f-43d0-adda-bba89eb0c091" />


### D. Expected Pricing Output

```
{
  "asking_price": 6.50,
  "comparable_median": 6.00,
  "price_deviation_percent": 8.33,
  "comparable_count": 5,
  "verdict": "Fair"
}
```

### E. Illustrative AI Output

**Price Explanation**

The asking price of ₹6.50 lakh is approximately 8.33% higher than the median asking price of comparable Hyundai i20 vehicles in the supplied dataset. Since the difference is within the defined ±10% threshold, the vehicle is classified as fairly priced according to this dataset.

**Pre-Purchase Checklist**

1. Inspect the engine for unusual noise and oil leakage.
2. Check clutch operation, brakes and tyre condition.
3. Verify service history and ownership documentation.
4. Arrange an independent mechanical inspection.

**Negotiation Points**

1. Compare the asking price with the five comparable listings.
2. Discuss whether the vehicle's service history and maintenance records support the asking price.
3. Request an independent inspection and use any documented repair requirements during negotiation.

The AI-generated suggestions are recommendations for buyer verification, not claims about the actual condition of the selected vehicle.

<img width="1600" height="858" alt="image" src="https://github.com/user-attachments/assets/b3e65500-34f6-4473-8460-dd99177b6f72" />


---

## 6. Test Results

Testing was performed to verify the accuracy of the deterministic pricing engine and its handling of different input conditions.

### A. Automated Testing

The Python pricing module was tested using automated unit tests.

**Execution command:**

```
python -m unittest discover -s tests -v
```

**Recorded result: 12 tests passed, 0 failed.**

| Test | Scenario | Expected Result | Actual Result | Status |
| --- | --- | --- | --- | --- |
| 1 | Asking price 5% above median | Fair | Fair | Pass |
| 2 | Asking price 11% above median | High | High | Pass |
| 3 | Asking price 11% below median | Low | Low | Pass |
| 4 | Exactly 10% above median | Fair | Fair | Pass |
| 5 | Exactly 10% below median | Fair | Fair | Pass |
| 6 | Only 2 comparables | Not enough data | Not enough data | Pass |
| 7 | Vehicle with 0 km driven | Valid filtering | Valid filtering | Pass |
| 8 | Exact year and mileage boundaries | Include boundary records | Included | Pass |
| 9 | Selected vehicle in dataset | Exclude selected vehicle | Excluded | Pass |
| 10 | Same model, different brand | Exclude different brand | Excluded | Pass |

Two additional automated validation tests cover dataset schema and invalid or duplicate identifiers.

### B. Manual Testing Requirements

The following end-to-end tests must be completed and recorded using the deployed application:

1. Upload the bundled CSV and verify the dataset preview.
2. Upload a CSV with missing columns and verify the error message.
3. Upload an empty or malformed CSV.
4. Select a rare model with fewer than three comparables.
5. Configure a valid Groq API key and generate AI insights.
6. Test the application with an invalid API key.
7. Verify that AI explanations never change the Python verdict.

**Current testing limitation:** The automated pricing tests passed, but the live Groq integration has encountered response-validation errors during deployment testing. The AI output must be successfully generated and verified before the application can be considered fully tested end to end.

---

## 7. Improvements and Future Enhancements

### A. Improvements Already Incorporated

**1. Rule-Based Pricing Assessment**

Pricing decisions are performed using deterministic Python logic instead of allowing an LLM to independently estimate vehicle prices.

**2. Minimum Comparable Requirement**

The application requires at least three comparable vehicles before producing a pricing verdict.

**3. Selected Vehicle Exclusion**

The selected vehicle is excluded from its own comparable group to avoid influencing its reference median.

**4. Secure API Key Management**

The Groq API key is accessed through Streamlit Community Cloud Secrets rather than being stored in application source code.

**5. Responsible AI Restrictions**

The system prevents the AI from making unsupported statements about vehicle condition, mechanical performance or accident history.

**6. Structured AI Responses**

Groq responses are requested using a defined JSON Schema and validated in Python before display.

### B. Future Enhancements

**1. Real-World Dataset Integration**

Replace or supplement synthetic records with verified used-car listings from reliable public datasets.

**2. Advanced Comparable Matching**

Introduce additional matching parameters such as fuel type, ownership count and vehicle variant.

**3. Machine Learning-Based Price Prediction**

Explore regression models such as Random Forest Regressor and Gradient Boosting to estimate vehicle prices using historical data.

This would be a separate analytical feature and should not replace the assignment's mandatory rule-based verdict.

**4. Geographical Price Analysis**

Introduce location-based comparisons because used-car prices can vary across regions.

**5. Interactive Visual Analytics**

Add interactive price distributions, vehicle depreciation trends and comparative charts.

**6. Vehicle Inspection Integration**

Allow users to enter verified inspection findings and maintenance information to improve the usefulness of purchase recommendations.

**7. Expanded AI Assistance**

Introduce additional buyer assistance, including document verification checklists, ownership-cost analysis and maintenance considerations.

**8. Dataset Confidence Indicators**

Display the number of comparable records and data coverage to help users understand the limitations of each price assessment.

---

## 8. Final Output

The final application is a browser-based Used Car Price Insight Assistant developed using Streamlit, Pandas and the Groq API.

It enables users to upload a used-car dataset, select a vehicle and evaluate its asking price against comparable vehicles.

The system performs comparable selection, median calculation and price classification through deterministic Python logic. Groq AI subsequently explains the assessment and generates a pre-purchase checklist and negotiation suggestions.

### Final Application Capabilities

- CSV upload and dataset validation.
- Vehicle selection.
- Comparable vehicle identification.
- Median price calculation.
- Rule-based Fair / High / Low classification.
- Insufficient-data handling.
- Comparable vehicle table.
- Price comparison visualisation.
- AI-generated price explanation.
- Fuel-specific and age-oriented inspection checklist.
- Three AI-generated negotiation points.

### Deployment

**Platform:** Streamlit Community Cloud

**AI Provider:** Groq API

**Model:** `openai/gpt-oss-20b`

**Source Code:** GitHub

**Live Application URL:** [https://myaiportfolio44110035-aahwujsmuci9czocstat4m.streamlit.app/](https://myaiportfolio44110035-aahwujsmuci9czocstat4m.streamlit.app/)

**GitHub Repository:** https://github.com/apexajay-rc/my_ai_portfolio_44110035

### Conclusion

The Used Car Price Insight Assistant demonstrates how traditional data-processing techniques can be combined with Generative AI to create a practical decision-support application.

By separating deterministic price calculations from AI-generated explanations, the application prioritises transparency, reproducibility and responsible AI usage.

The project establishes a foundation for more advanced used-car analysis systems that can incorporate real-world datasets, predictive modelling and additional buyer-assistance capabilities.

**Responsible AI Disclaimer:** The generated assessment is an estimate based on the supplied dataset. It is not a professional vehicle valuation, verified transaction price or mechanical-condition report. Buyers should independently inspect the vehicle and verify its documents before purchasing.
