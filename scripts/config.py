"""
scripts/config.py
Central reference data + tax constants for the whole pipeline. Every other
script (01-04) and the Streamlit app import from here, so this is the one
file to edit when refreshing data sources.

All figures are illustrative / representative approximations built for this
demo — see README.md for sourcing notes and how to replace each one with a
live pull (Adzuna India, PLFS, Numbeo).
"""

# ============================================================
# API KEYS — paste your own, or set as environment variables before running
# scripts/01_fetch_jobs.py. Left blank, the pipeline runs on synthetic data.
# ============================================================
import os

ADZUNA_APP_ID = os.environ.get("ADZUNA_APP_ID", "")
ADZUNA_APP_KEY = os.environ.get("ADZUNA_APP_KEY", "")
ADZUNA_BASE_URL = "https://api.adzuna.com/v1/api/jobs/in/search"

TARGET_ROLES = [
    "Software Engineer", "Senior Software Engineer", "Data Scientist",
    "Data Analyst", "Machine Learning Engineer", "DevOps Engineer",
    "Product Manager", "Business Analyst", "UI UX Designer",
    "QA Engineer", "Cloud Architect", "HR Manager",
    "Digital Marketing Manager", "Sales Manager", "Financial Analyst",
]

# ============================================================
# CITY REFERENCE — city -> (state, HRA tier X/Y/Z, cost-of-living index)
# Cost-of-living index is relative to a national average of 100.
# ============================================================
CITY_REFERENCE = {
    "Mumbai":        ("Maharashtra",    "X", 145),
    "Delhi":         ("Delhi",          "X", 122),
    "Bengaluru":     ("Karnataka",      "X", 118),
    "Gurugram":      ("Haryana",        "X", 125),
    "Chennai":       ("Tamil Nadu",     "X", 100),
    "Kolkata":       ("West Bengal",    "X", 95),
    "Hyderabad":     ("Telangana",      "X", 105),
    "Pune":          ("Maharashtra",    "X", 108),
    "Ahmedabad":     ("Gujarat",        "X", 90),
    "Jaipur":        ("Rajasthan",      "Y", 80),
    "Lucknow":       ("Uttar Pradesh",  "Y", 75),
    "Chandigarh":    ("Chandigarh",     "Y", 95),
    "Nagpur":        ("Maharashtra",    "Y", 78),
    "Indore":        ("Madhya Pradesh", "Y", 76),
    "Coimbatore":    ("Tamil Nadu",     "Y", 80),
    "Kochi":         ("Kerala",         "Y", 88),
    "Vadodara":      ("Gujarat",        "Y", 82),
    "Surat":         ("Gujarat",        "Y", 85),
    "Visakhapatnam": ("Andhra Pradesh", "Y", 78),
    "Bhopal":        ("Madhya Pradesh", "Y", 72),
    "Patna":         ("Bihar",          "Y", 68),
    "Bhubaneswar":   ("Odisha",         "Z", 70),
    "Ranchi":        ("Jharkhand",      "Z", 65),
    "Raipur":        ("Chhattisgarh",   "Z", 66),
    "Dehradun":      ("Uttarakhand",    "Z", 75),
    "Guwahati":      ("Assam",         "Z", 72),
    "Mysuru":        ("Karnataka",      "Z", 74),
    "Nashik":        ("Maharashtra",    "Z", 76),
    "Vijayawada":    ("Andhra Pradesh", "Z", 70),
    "Jodhpur":       ("Rajasthan",      "Z", 68),
}

# Approximate city centroid coordinates, for map visualizations in the app
CITY_COORDS = {
    "Mumbai": (19.0760, 72.8777), "Delhi": (28.6139, 77.2090),
    "Bengaluru": (12.9716, 77.5946), "Gurugram": (28.4595, 77.0266),
    "Chennai": (13.0827, 80.2707), "Kolkata": (22.5726, 88.3639),
    "Hyderabad": (17.3850, 78.4867), "Pune": (18.5204, 73.8567),
    "Ahmedabad": (23.0225, 72.5714), "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462), "Chandigarh": (30.7333, 76.7794),
    "Nagpur": (21.1458, 79.0882), "Indore": (22.7196, 75.8577),
    "Coimbatore": (11.0168, 76.9558), "Kochi": (9.9312, 76.2673),
    "Vadodara": (22.3072, 73.1812), "Surat": (21.1702, 72.8311),
    "Visakhapatnam": (17.6868, 83.2185), "Bhopal": (23.2599, 77.4126),
    "Patna": (25.5941, 85.1376), "Bhubaneswar": (20.2961, 85.8245),
    "Ranchi": (23.3441, 85.3096), "Raipur": (21.2514, 81.6296),
    "Dehradun": (30.3165, 78.0322), "Guwahati": (26.1445, 91.7362),
    "Mysuru": (12.2958, 76.6394), "Nashik": (19.9975, 73.7898),
    "Vijayawada": (16.5062, 80.6480), "Jodhpur": (26.2389, 73.0243),
}

# Raw scraped/typed city variants -> canonical CITY_REFERENCE key
CITY_ALIASES = {
    "bangalore": "Bengaluru", "bombay": "Mumbai", "calcutta": "Kolkata",
    "madras": "Chennai", "gurgaon": "Gurugram", "mysore": "Mysuru",
    "poona": "Pune", "cochin": "Kochi", "new delhi": "Delhi",
    "ncr": "Delhi",
}

STATES_WITH_PROFESSIONAL_TAX = {
    "Maharashtra", "Karnataka", "West Bengal", "Telangana", "Gujarat",
    "Madhya Pradesh", "Assam", "Tamil Nadu", "Kerala", "Andhra Pradesh",
}
PROFESSIONAL_TAX_ANNUAL = 2500  # illustrative flat figure where it applies

# ============================================================
# TAX CONSTANTS — New Regime, FY2025-26 / FY2026-27 (unchanged in Budget 2026)
# ============================================================
NEW_REGIME_SLABS = [
    (400_000, 0.00), (800_000, 0.05), (1_200_000, 0.10),
    (1_600_000, 0.15), (2_000_000, 0.20), (2_400_000, 0.25),
    (float("inf"), 0.30),
]
REBATE_THRESHOLD = 1_200_000        # Sec 87A: zero tax up to this taxable income
MARGINAL_RELIEF_CEILING = 1_300_000  # marginal relief tapering band just above it
CESS_RATE = 0.04
STANDARD_DEDUCTION = 75_000

# Simplified CTC structure assumptions
BASIC_PCT_OF_CTC = 0.40
EMPLOYER_EPF_PCT_OF_BASIC = 0.12
EMPLOYEE_EPF_PCT_OF_BASIC = 0.12
GRATUITY_PCT_OF_BASIC = 0.0481

# ============================================================
# SKILL KEYWORD BANK — dictionary-based NLP extraction (mirrors the original
# project's approach: simple keyword presence, not a trained NER model)
# ============================================================
SKILL_KEYWORDS = [
    "Python", "SQL", "AWS", "Kubernetes", "Machine Learning",
    "Generative AI", "Cybersecurity", "Salesforce", "Power BI",
    "Product Strategy", "Docker", "React", "Tableau",
]
