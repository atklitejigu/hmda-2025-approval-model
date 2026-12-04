"""Build the model sample from the raw 2025 HMDA file."""
import numpy as np
import pandas as pd

from src import config


def dti_group(value):
    """Group HMDA's mixed DTI values into bins."""
    if pd.isna(value):
        return np.nan
    fixed = {"<20%": "Under 36%", "20%-<30%": "Under 36%", "30%-<36%": "Under 36%",
             "50%-60%": "50% to 60%", ">60%": "Over 60%"}
    if value in fixed:
        return fixed[value]
    try:
        n = float(value)
    except ValueError:
        return np.nan            # "Exempt" and other codes
    return "36% to 43%" if n <= 43 else "44% to 49%"


def build_sample():
    df = pd.read_csv(config.RAW, dtype=str)
    steps = [("Raw applications", len(df))]

    # Core sample: home purchase, first lien, principal residence
    df = df[(df["loan_purpose"] == "1") & (df["lien_status"] == "1")
            & (df["occupancy_type"] == "1")]
    steps.append(("Core sample", len(df)))

    # Outcome: 1 = originated or approved not accepted, 0 = denied
    df["approved"] = df["action_taken"].isin(["1", "2"]).astype(int)

    # Race and ethnicity (Hispanic of any race shown as Hispanic or Latino)
    race_map = {"White": "White", "Black or African American": "Black",
                "Asian": "Asian", "Joint": "Joint"}
    df["race_group"] = df["derived_race"].map(race_map)
    df.loc[df["derived_ethnicity"] == "Hispanic or Latino", "race_group"] = "Hispanic or Latino"
    df = df[df["race_group"].isin(config.RACE_ORDER)]
    steps.append(("Race group known", len(df)))

    # Income in dollars, grouped
    income = pd.to_numeric(df["income"], errors="coerce") * 1000
    df["income_group"] = pd.cut(income, [-np.inf, 75_000, 150_000, 250_000, np.inf],
                                labels=config.INCOME_ORDER, right=False)

    # Debt to income and loan to value
    df["dti_group"] = df["debt_to_income_ratio"].apply(dti_group)
    ltv = pd.to_numeric(df["loan_to_value_ratio"], errors="coerce")
    df["ltv_group"] = pd.cut(ltv, [-np.inf, 80, 90, 95, np.inf],
                             labels=["80% or less", "Over 80% to 90%",
                                     "Over 90% to 95%", "Over 95%"])

    # Loan amount (log scale) and loan type
    df["log_loan_amount"] = np.log(pd.to_numeric(df["loan_amount"], errors="coerce"))
    df["loan_type"] = df["loan_type"].map({"1": "Conventional", "2": "FHA",
                                           "3": "VA", "4": "USDA"})

    keep = ["approved", "race_group", "income_group", "dti_group",
            "ltv_group", "log_loan_amount", "loan_type"]
    df = df[keep].dropna()
    steps.append(("Complete on all model variables", len(df)))

    return df, steps


if __name__ == "__main__":
    sample, steps = build_sample()
    for name, n in steps:
        print(f"{name:35s} {n:>8,}")
    sample.to_csv(config.MODEL_SAMPLE, index=False)
    print(f"\nApproval rate: {sample['approved'].mean():.1%}")
    print(sample.groupby("race_group")["approved"].agg(["count", "mean"]).round(3))
    print("\nSaved:", config.MODEL_SAMPLE.relative_to(config.ROOT))
