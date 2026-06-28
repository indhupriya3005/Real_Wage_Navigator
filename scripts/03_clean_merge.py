"""
scripts/03_clean_merge.py
The core ETL pipeline — India edition.

Key differences from the original US version:
  1. City-name standardization uses CITY_ALIASES (Bengaluru/Bangalore,
     Mumbai/Bombay, etc.) instead of US city/state fuzzy matching.
  2. Missing economic/cost-of-living data is imputed by CITY TIER (X/Y/Z),
     not by STATE — city tier is the more meaningful grouping for cost of
     living in India, where two cities in the same state can differ a lot.
  3. Adds a Real-Wage Index per listing: nominal salary -> take-home (new
     regime tax + EPF + professional tax) -> cost-of-living adjusted value.

Inputs:  data/raw_jobs_multi.csv, data/raw_economy.csv, data/cost_of_living_india.csv
Output:  data/cleaned_master.csv
"""

import os
import sys

import numpy as np
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import config as cfg
from scripts import tax_utils

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def standardize_city(raw_city: str) -> str:
    """Map a raw scraped city string to its canonical CITY_REFERENCE key."""
    if not isinstance(raw_city, str):
        return None
    key = raw_city.strip().lower()
    canonical = cfg.CITY_ALIASES.get(key)
    if canonical:
        return canonical
    # try a direct case-insensitive match against CITY_REFERENCE keys
    for city in cfg.CITY_REFERENCE:
        if city.lower() == key:
            return city
    return None  # unmatched -> will show up as missing, same as a failed join in the US version


def build_cost_of_living_table() -> pd.DataFrame:
    """Static India city cost-of-living reference (the 'Numbeo' role in the original)."""
    rows = [
        {"city": city, "state": state, "tier": tier, "cost_of_living_index": col}
        for city, (state, tier, col) in cfg.CITY_REFERENCE.items()
    ]
    return pd.DataFrame(rows)


def report_missingness(df: pd.DataFrame, columns: list[str], label: str):
    print(f"\n--- Missingness report: {label} ---")
    for col in columns:
        if col in df.columns:
            pct = df[col].isna().mean() * 100
            print(f"  {col:30s} {pct:5.1f}% missing")
        else:
            print(f"  {col:30s} (column not present)")


def main():
    jobs = pd.read_csv(os.path.join(DATA_DIR, "raw_jobs_multi.csv"))
    economy = pd.read_csv(os.path.join(DATA_DIR, "raw_economy.csv"))
    col_table = build_cost_of_living_table()
    col_table.to_csv(os.path.join(DATA_DIR, "cost_of_living_india.csv"), index=False)

    # ---- 1. Standardize city names (the step that broke the US merge) ----
    jobs["city"] = jobs["city_raw"].apply(standardize_city)
    unmatched = jobs["city"].isna().sum()
    if unmatched:
        print(f"[warn] {unmatched} listings had a city that didn't match any known alias — "
              f"these rows will carry missing tier/state/cost-of-living data after merge.")

    # ---- 2. Attach tier/state/cost-of-living from the static reference ----
    ref = col_table.set_index("city")[["state", "tier", "cost_of_living_index"]]
    jobs = jobs.join(ref, on="city")

    report_missingness(
        jobs,
        ["contract_time", "contract_type", "latitude", "longitude", "salary_max",
         "state", "tier", "cost_of_living_index"],
        "after city join, before economy merge",
    )

    # ---- 3. Merge state-level unemployment data ----
    jobs = jobs.merge(economy, on="state", how="left")

    report_missingness(
        jobs,
        ["cost_of_living_index", "unemployment_rate"],
        "after merge, BEFORE imputation",
    )

    # ---- 4. Impute missing cost-of-living / unemployment by CITY TIER ----
    # (the original US project imputed by STATE; tier is the better grouping here)
    for col in ["cost_of_living_index", "unemployment_rate"]:
        tier_means = jobs.groupby("tier")[col].transform("mean")
        jobs[col] = jobs[col].fillna(tier_means)
        jobs[col] = jobs[col].fillna(jobs[col].mean())  # final fallback: overall mean

    report_missingness(
        jobs,
        ["cost_of_living_index", "unemployment_rate"],
        "AFTER tier-level imputation",
    )

    # ---- 5. Real-Wage calculation for every listing with a salary ----
    def row_real_wage(row):
        if pd.isna(row.get("salary_max")) and pd.isna(row.get("salary_min")):
            return pd.Series({"ctc_lpa": np.nan, "net_monthly": np.nan, "real_wage_index": np.nan})
        salary = row["salary_max"] if pd.notna(row.get("salary_max")) else row["salary_min"]
        ctc_lpa = salary / 100_000
        state = row["state"] if pd.notna(row.get("state")) else "Unknown"
        breakdown = tax_utils.ctc_breakdown(salary, state)
        col_index = row["cost_of_living_index"] if pd.notna(row.get("cost_of_living_index")) else 100
        rwi = tax_utils.real_wage_index(breakdown["net_monthly"], col_index)
        return pd.Series({"ctc_lpa": ctc_lpa, "net_monthly": breakdown["net_monthly"], "real_wage_index": rwi})

    real_wage_cols = jobs.apply(row_real_wage, axis=1)
    jobs = pd.concat([jobs, real_wage_cols], axis=1)

    # ---- 6. Skill extraction (dictionary-based, feeds 04_train_models.py) ----
    SKILLS = [
        "Python", "SQL", "AWS", "Kubernetes", "Machine Learning", "Generative AI",
        "Cybersecurity", "Salesforce", "Power BI", "Product Strategy", "Docker",
        "React", "Tableau",
    ]
    descriptions = jobs["description"].fillna("").str.lower()
    for skill in SKILLS:
        jobs[f"skill_{skill.lower().replace(' ', '_')}"] = descriptions.str.contains(skill.lower()).astype(int)

    out_path = os.path.join(DATA_DIR, "cleaned_master.csv")
    jobs.to_csv(out_path, index=False)
    print(f"\nSaved {len(jobs)} cleaned rows -> {out_path}")


if __name__ == "__main__":
    main()
