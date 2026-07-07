"""
generate_data.py
Generates a synthetic KRI (Key Risk Indicator) dataset and saves it as CSV.
Run this once before starting the Streamlit app (app.py auto-runs it too if
the CSV is missing).
"""

import pandas as pd
import numpy as np
from datetime import datetime

np.random.seed(42)

DEPARTMENTS = ["Finance", "Operations", "IT", "HR", "Compliance", "Sales"]
REGIONS = ["North", "South", "East", "West"]

def generate_kri_data(n_months=24):
    dates = pd.date_range(end=datetime.today(), periods=n_months, freq="MS")

    rows = []
    for date in dates:
        for dept in DEPARTMENTS:
            for region in REGIONS:
                # Risk Exposure KRI (in $ '000s) - base + trend + noise
                risk_exposure = max(
                    0,
                    np.random.normal(loc=500, scale=150)
                    + (dept == "Finance") * 200
                    + (dept == "IT") * 100
                )

                # Compliance breach KRI - count of breaches per month
                compliance_breach = max(
                    0,
                    int(np.random.poisson(lam=3)
                        + (dept == "Compliance") * 2
                        + (region == "South") * 1)
                )

                # Operational loss KRI (in $ '000s)
                operational_loss = max(
                    0,
                    np.random.normal(loc=80, scale=40)
                    + (dept == "Operations") * 60
                )

                rows.append({
                    "Date": date,
                    "Department": dept,
                    "Region": region,
                    "Risk_Exposure_KRI": round(risk_exposure, 2),
                    "Compliance_Breach_KRI": compliance_breach,
                    "Operational_Loss_KRI": round(operational_loss, 2),
                })

    df = pd.DataFrame(rows)
    return df


if __name__ == "__main__":
    df = generate_kri_data()
    df.to_csv("data/kri_data.csv", index=False)
    print(f"Generated {len(df)} rows -> data/kri_data.csv")
