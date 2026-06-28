"""
scripts/02_fetch_economy.py
India has no live, free API equivalent to the US BLS. The Periodic Labour
Force Survey (PLFS), published by India's National Statistical Office
(MoSPI), is the closest official source for state-wise unemployment data —
but it's released as periodic bulletins, not a queryable API.

So this script treats it the same way the original project treated Numbeo:
a static reference table, refreshed manually when a new PLFS bulletin drops.
Swap PLFS_UNEMPLOYMENT_RATE below for the latest published figures as needed.

Output: data/raw_economy.csv
"""

import os
import pandas as pd

# Illustrative state-wise unemployment rate (%), PLFS-style.
# Replace with the latest PLFS bulletin figures for production use.
PLFS_UNEMPLOYMENT_RATE = {
    "Maharashtra": 4.2, "Delhi": 5.6, "Karnataka": 3.8, "Haryana": 6.1,
    "Tamil Nadu": 4.9, "West Bengal": 4.5, "Telangana": 4.0, "Gujarat": 3.4,
    "Rajasthan": 5.2, "Uttar Pradesh": 5.8, "Chandigarh": 4.7,
    "Madhya Pradesh": 4.4, "Kerala": 6.8, "Andhra Pradesh": 5.0,
    "Bihar": 6.9, "Odisha": 4.6, "Jharkhand": 5.3, "Chhattisgarh": 4.1,
    "Uttarakhand": 5.5, "Assam": 4.8,
}

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw_economy.csv")


def main():
    df = pd.DataFrame(
        [{"state": state, "unemployment_rate": rate} for state, rate in PLFS_UNEMPLOYMENT_RATE.items()]
    )
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved {len(df)} state economic rows -> {OUTPUT_PATH}")
    print("Source: illustrative PLFS-style figures. Replace with the latest MoSPI/PLFS bulletin for production use.")


if __name__ == "__main__":
    main()
