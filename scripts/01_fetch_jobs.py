"""
scripts/01_fetch_jobs.py
Pulls live job listings from the Adzuna India API for each role in
config.TARGET_ROLES across every city in config.CITY_REFERENCE.

If ADZUNA_APP_ID / ADZUNA_APP_KEY are not set, falls back to generating a
synthetic sample dataset so the rest of the pipeline (clean/merge -> train ->
app) can still be run end-to-end without API keys. This mirrors the original
US project shipping "Pre-computed data is included."

Output: data/raw_jobs_multi.csv
"""

import os
import sys
import time
import random

import pandas as pd
import requests

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import config as cfg

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw_jobs_multi.csv")

# Skills the synthetic generator (and a real NLP step) looks for in descriptions
SKILL_BANK = [
    "Python", "SQL", "AWS", "Kubernetes", "Machine Learning",
    "Generative AI", "Cybersecurity", "Salesforce", "Power BI",
    "Product Strategy", "Docker", "React", "Tableau",
]


def fetch_live(role: str, city: str, results_per_page: int = 20) -> list[dict]:
    """One Adzuna India API call for a given role + city."""
    params = {
        "app_id": cfg.ADZUNA_APP_ID,
        "app_key": cfg.ADZUNA_APP_KEY,
        "what": role,
        "where": city,
        "results_per_page": results_per_page,
        "content-type": "application/json",
    }
    resp = requests.get(f"{cfg.ADZUNA_BASE_URL}/1", params=params, timeout=15)
    resp.raise_for_status()
    payload = resp.json()

    rows = []
    for item in payload.get("results", []):
        rows.append({
            "title": item.get("title"),
            "company": (item.get("company") or {}).get("display_name"),
            "city_raw": city,
            "salary_min": item.get("salary_min"),
            "salary_max": item.get("salary_max"),
            "contract_type": item.get("contract_type"),
            "contract_time": item.get("contract_time"),
            "latitude": item.get("latitude"),
            "longitude": item.get("longitude"),
            "description": item.get("description"),
            "role_query": role,
            "redirect_url": item.get("redirect_url"),
        })
    return rows


def generate_synthetic_row(role: str, city: str) -> dict:
    """A plausible fake listing, used only when no API key is configured."""
    state, tier, col_index = cfg.CITY_REFERENCE[city]
    tier_multiplier = {"X": 1.0, "Y": 0.62, "Z": 0.45}[tier]
    base_lpa = {
        "Software Engineer": 13, "Senior Software Engineer": 25, "Data Scientist": 20,
        "Data Analyst": 9, "Machine Learning Engineer": 22, "DevOps Engineer": 15,
        "Product Manager": 32, "Business Analyst": 12, "UI UX Designer": 13,
        "QA Engineer": 10, "Cloud Architect": 31, "HR Manager": 15,
        "Digital Marketing Manager": 13, "Sales Manager": 16, "Financial Analyst": 12,
    }.get(role, 12)

    mid_lpa = base_lpa * tier_multiplier * random.uniform(0.85, 1.2)
    spread = mid_lpa * 0.25
    salary_min = max(2.5, mid_lpa - spread) * 100_000
    salary_max = (mid_lpa + spread) * 100_000

    n_skills = random.randint(1, 4)
    mentioned_skills = random.sample(SKILL_BANK, n_skills)
    description = (
        f"We are hiring a {role} in {city}. Looking for experience with "
        + ", ".join(mentioned_skills) + ". Great team, hybrid work."
    )

    missing_contract_type = random.random() < 0.95   # mirrors the ~96% gap seen in real Adzuna data
    missing_contract_time = random.random() < 0.45
    missing_latlon = random.random() < 0.10

    return {
        "title": role,
        "company": f"Company {random.randint(100,999)}",
        "city_raw": city if random.random() > 0.08 else city.lower(),  # inject case variants
        "salary_min": round(salary_min, -2),
        "salary_max": round(salary_max, -2) if random.random() > 0.003 else None,
        "contract_type": None if missing_contract_type else random.choice(["permanent", "contract"]),
        "contract_time": None if missing_contract_time else "full_time",
        "latitude": None if missing_latlon else round(random.uniform(8.0, 32.0), 4),
        "longitude": None if missing_latlon else round(random.uniform(70.0, 90.0), 4),
        "description": description,
        "role_query": role,
        "redirect_url": "https://example.com/job",
    }


def main():
    use_live = bool(cfg.ADZUNA_APP_ID and cfg.ADZUNA_APP_KEY)
    rows = []

    if use_live:
        print("ADZUNA_APP_ID / ADZUNA_APP_KEY found — fetching live India job data...")
        for role in cfg.TARGET_ROLES:
            for city in cfg.CITY_REFERENCE:
                try:
                    rows.extend(fetch_live(role, city))
                    time.sleep(0.3)  # be polite to the API
                except requests.RequestException as e:
                    print(f"  [warn] {role} / {city} failed: {e}")
    else:
        print("No Adzuna API key found in environment — generating a synthetic sample dataset instead.")
        print("Set ADZUNA_APP_ID and ADZUNA_APP_KEY to pull live India listings.")
        random.seed(42)
        for role in cfg.TARGET_ROLES:
            for city in cfg.CITY_REFERENCE:
                n_listings = random.randint(2, 5)
                for _ in range(n_listings):
                    rows.append(generate_synthetic_row(role, city))

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved {len(df)} job rows -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
