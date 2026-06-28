# 🪙 Real-Wage Career Calculator — India Edition

### *Don't just chase the highest salary. Chase the highest value.*

## 📖 Project Overview
The **Real-Wage Career Calculator (India Edition)** is a data science
application that helps job seekers understand the true purchasing power of
a CTC offer in India. **₹12,00,000 in Mumbai is not ₹12,00,000 in
Bhubaneswar** once income tax, EPF, professional tax, and cost of living
are factored in. This project scrapes job listings, integrates them with
state labour data and city-level cost of living, and trains a model to
predict the real, take-home, location-adjusted value of any tech or
business role across India.

This is a full rebuild of the original US-market version of this project —
same three-source ETL architecture, but every data source, the tax engine,
and the geography model are rebuilt for India.

## 🚀 Features
* **Job Market Data:** Adzuna India API integration (falls back to a
  synthetic sample dataset if no API key is set, so the pipeline always runs).
* **Real-Wage Engine:** New-regime income tax, EPF, and state professional
  tax — converts CTC into actual take-home, then adjusts for cost of living.
* **Salary Predictor:** A Random Forest model predicting fair-market CTC for
  a role in a given city tier.
* **Skill Analyzer:** Dictionary-based NLP over job descriptions + Linear
  Regression to quantify the rupee value of skills like Python, AWS, or
  Generative AI experience.
* **City Explorer:** An interactive PyDeck map of cost-of-living and HRA
  tier across 30 Indian cities.

## 📊 Data Sources (3-Source Integration)
1. **Job Listings (Adzuna India API):** job titles, companies, salaries,
   descriptions. *(Synthetic fallback included — see below.)*
2. **Economic Risk (PLFS / MoSPI):** state-wise unemployment, the closest
   official Indian equivalent to the US BLS. Published as periodic
   bulletins rather than a live API, so it's treated as a static reference
   table here — refresh `scripts/02_fetch_economy.py` when a new PLFS
   bulletin drops.
3. **Cost of Living (Numbeo + HRA City Tiers):** static cost-of-living
   index per city, layered with the government's official X/Y/Z HRA city
   classification.

## 🛠️ Methodology & Pipeline
Run end-to-end via the numbered scripts in `scripts/`:

### 1. Data Cleaning & Integration (`scripts/03_clean_merge.py`)
* **City Alias Matching:** standardizes spelling variants (Bengaluru /
  Bangalore, Mumbai / Bombay, Kolkata / Calcutta, Gurugram / Gurgaon...)
  before joining — this is the exact step whose absence caused a ~70%
  post-merge missingness bug in the original US version's audit. Fixed
  here by joining on a canonical alias table instead of raw strings.
* **City-Tier-Level Imputation:** if a city's economic/cost-of-living data
  is still missing after the join, the pipeline fills it with the average
  for that city's **HRA tier (X/Y/Z)** — not its state. Tier is the more
  meaningful cost-of-living grouping in India, where two cities in the same
  state can differ sharply.

### 2. Machine Learning Models (`scripts/04_train_models.py`)
* **Salary Prediction (Regression):** a `RandomForestRegressor` trained on
  Role + City Tier + State, predicting CTC (LPA).
* **Skill Valuation (NLP):** dictionary-based keyword extraction over job
  descriptions, combined with Linear Regression, to quantify each skill's
  dollar — sorry, rupee — value.

### 3. Real-Wage Calculation (`scripts/tax_utils.py`)
Shared by both the ETL script and the Streamlit app, so the number you see
in the dashboard matches the number baked into every training row:
* New-regime income tax (FY2025-26 / FY2026-27 slabs, Section 87A rebate +
  marginal relief, 4% cess)
* Employer & employee EPF (12% of assumed Basic)
* State professional tax (flat illustrative figure where applicable)
* Cost-of-living-adjusted **Real-Wage Index** (national average = 100)

## 💻 Installation & Usage

### Prerequisites
* Python 3.10+
* Adzuna API key (free, optional — pipeline runs on synthetic data without it)

### Setup
```bash
cd india-real-wage-calculator
pip install -r requirements.txt
```

### Configure keys (optional)
Open `scripts/config.py` and paste your Adzuna India keys, or set them as
environment variables:
```bash
export ADZUNA_APP_ID="your_id"
export ADZUNA_APP_KEY="your_key"
```
Without keys, `01_fetch_jobs.py` generates a synthetic sample dataset
instead, so the rest of the pipeline still runs.

### Run the data pipeline (optional — pre-computed data is included)
```bash
python scripts/01_fetch_jobs.py
python scripts/02_fetch_economy.py
python scripts/03_clean_merge.py
python scripts/04_train_models.py
```

### Launch the app
```bash
streamlit run app/Home.py
```
The sidebar gives you four pages: **Calculator**, **Salary Predictor**,
**City Explorer**, and **Skill Analyzer**.

## 📂 File Structure
```text
india-real-wage-calculator/
├── app/
│   ├── Home.py                  # Landing page (mirrors original App_Info.py)
│   └── pages/
│       ├── 1_Calculator.py       # Real-wage ledger calculator
│       ├── 2_Salary_Predictor.py # ML salary prediction
│       ├── 3_City_Explorer.py    # PyDeck cost-of-living map
│       └── 4_Skill_Analyzer.py   # Skill premium chart
├── data/
│   ├── raw_jobs_multi.csv        # Job listings (live or synthetic)
│   ├── raw_economy.csv           # PLFS-style state unemployment
│   ├── cost_of_living_india.csv  # City tier + cost-of-living reference
│   └── cleaned_master.csv        # Final merged, imputed, real-wage-scored dataset
├── models/
│   ├── salary_model.pkl          # Trained Random Forest model
│   ├── label_encoders.pkl        # Encoders for role/tier/state
│   └── top_skills.csv            # Skill premium results
├── scripts/
│   ├── config.py                 # API keys, city/tier/tax reference data
│   ├── tax_utils.py              # Shared CTC → take-home calculation
│   ├── 01_fetch_jobs.py          # Adzuna India scraper (+ synthetic fallback)
│   ├── 02_fetch_economy.py       # PLFS-style state unemployment table
│   ├── 03_clean_merge.py         # ETL: alias matching, tier imputation, real-wage calc
│   └── 04_train_models.py        # ML training
├── requirements.txt
└── README.md
```

## ⚠️ Disclaimer
All tax, EPF, professional tax, cost-of-living, and salary-benchmark
figures shipped in this project are simplified, illustrative
approximations:
- Tax model: new regime only, assumes a CTC split of 40% Basic / 12%
  Employer EPF on Basic / 4.81% Gratuity on Basic. Old-regime deductions
  (80C, HRA exemption, etc.) are not modeled.
- Professional tax is a flat illustrative ₹2,500/year for states known to
  levy it — real PT slabs are more granular and vary by municipality.
- PLFS unemployment figures and Numbeo-style cost-of-living indices are
  representative placeholders, not a live data pull.

This tool is **not** a substitute for advice from a chartered accountant,
payroll professional, or financial advisor, and shouldn't be the sole basis
for accepting a job offer or filing a tax return.

## 🔭 Next steps for production use
* Wire up a real Adzuna India key and re-run the pipeline on live listings.
* Replace `PLFS_UNEMPLOYMENT_RATE` in `scripts/02_fetch_economy.py` with
  the latest published MoSPI/PLFS bulletin figures.
* Replace the static `CITY_REFERENCE` cost-of-living indices with a live
  Numbeo pull, and expand the city list beyond the current 30.
* Add old-regime tax support and let users toggle between regimes in the
  calculator.
