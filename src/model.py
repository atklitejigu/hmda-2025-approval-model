"""Fit four logistic models of approval and compute adjusted approval rates by race."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from src import config

RACE = f"C(race_group, Treatment('{config.BASE_RACE}'))"
INCOME = f"C(income_group, Treatment('{config.BASE_INCOME}'))"
CONTROLS = ("C(dti_group, Treatment('Under 36%'))"
            " + C(ltv_group, Treatment('80% or less'))"
            " + log_loan_amount"
            " + C(loan_type, Treatment('Conventional'))")

FORMULAS = {
    "1. Race only": f"approved ~ {RACE}",
    "2. + Income": f"approved ~ {RACE} + {INCOME}",
    "3. + DTI, LTV, loan size, loan type": f"approved ~ {RACE} + {INCOME} + {CONTROLS}",
    "4. + Race x income": f"approved ~ {RACE} * {INCOME} + {CONTROLS}",
}


def adjusted_rates(result, data):
    """Average predicted approval if every applicant had each race in turn."""
    return {race: result.predict(data.assign(race_group=race)).mean()
            for race in config.RACE_ORDER}


def fit_all(data):
    rows, results = [], {}
    for name, formula in FORMULAS.items():
        result = smf.logit(formula, data=data).fit(disp=False, cov_type="HC1")
        results[name] = result
        rates = adjusted_rates(result, data)
        rows.append({"model": name, "n": int(result.nobs),
                     "pseudo_r2": round(result.prsquared, 3),
                     **{race: round(rate * 100, 1) for race, rate in rates.items()},
                     "black_white_gap": round((rates["White"] - rates["Black"]) * 100, 1),
                     "hispanic_white_gap": round((rates["White"] - rates["Hispanic or Latino"]) * 100, 1)})
    return pd.DataFrame(rows), results


def odds_table(result):
    ci = result.conf_int()
    return pd.DataFrame({"odds_ratio": np.exp(result.params),
                         "ci_low": np.exp(ci[0]), "ci_high": np.exp(ci[1]),
                         "p_value": result.pvalues}).round(3)


if __name__ == "__main__":
    data = pd.read_csv(config.MODEL_SAMPLE)
    comparison, results = fit_all(data)
    comparison.to_csv(config.TABLES / "model_comparison.csv", index=False)
    odds_table(results["3. + DTI, LTV, loan size, loan type"]).to_csv(
        config.TABLES / "odds_ratios_model3.csv")

    pd.set_option("display.width", 200)
    print(comparison.to_string(index=False))
    print("\nSaved: outputs/tables/model_comparison.csv, outputs/tables/odds_ratios_model3.csv")
