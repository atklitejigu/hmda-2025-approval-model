"""Streamlit app: how much of the 2025 mortgage approval gap do underwriting factors explain?"""
import re

import pandas as pd
import streamlit as st

from src import config

st.set_page_config(page_title="HMDA 2025 Approval Model", layout="wide")

comparison = pd.read_csv(config.TABLES / "model_comparison.csv")
odds = pd.read_csv(config.TABLES / "odds_ratios_model3.csv", index_col=0)
raw, adjusted = comparison.iloc[0], comparison.iloc[2]

NAMES = {"race_group": "Race", "income_group": "Income", "dti_group": "DTI",
         "ltv_group": "LTV", "loan_type": "Loan type"}
GROUP_ORDER = ["Race", "Income", "DTI", "LTV", "Loan amount (log)", "Loan type"]


def readable(term):
    """Turn a statsmodels term into a plain label, e.g. Race: Black."""
    match = re.match(r"C\((\w+), Treatment\('.*?'\)\)\[T\.(.*)\]", term)
    if match:
        return f"{NAMES.get(match.group(1), match.group(1))}: {match.group(2)}"
    return {"log_loan_amount": "Loan amount (log)"}.get(term, term)


def sort_key(label):
    """Order rows by variable group, and income bands from low to high."""
    group, _, level = label.partition(": ")
    rank = config.INCOME_ORDER.index(level) if level in config.INCOME_ORDER else 0
    return (GROUP_ORDER.index(group) if group in GROUP_ORDER else 99, rank, level)


st.title("How much of the mortgage approval gap do underwriting factors explain?")
st.caption("2025 HMDA, Arlington, Alexandria, Reston metro division (MSA/MD 11694). "
           "Home purchase, first lien, principal residence applications.")

c1, c2, c3 = st.columns(3)
c1.metric("Black and White gap, raw", f"{raw['black_white_gap']:.1f} pts")
c2.metric("Black and White gap, adjusted", f"{adjusted['black_white_gap']:.1f} pts",
          f"{adjusted['black_white_gap'] - raw['black_white_gap']:.1f} pts", delta_color="inverse")
c3.metric("Share of gap explained", f"{1 - adjusted['black_white_gap'] / raw['black_white_gap']:.0%}")

summary_path = config.ROOT / "outputs" / "summary.md"
if summary_path.exists():
    st.subheader("Summary")
    st.markdown(summary_path.read_text())
    st.caption("Drafted with the Claude API from the result tables (src/summarize.py). "
               "Every number was checked against the tables and the text reviewed by the author.")

st.subheader("The gap as controls are added")
st.image(str(config.FIGURES / "gap_by_model.png"), width=900)
st.dataframe(
    comparison.rename(columns={"model": "Model", "n": "Applications", "pseudo_r2": "Pseudo R2",
                               "black_white_gap": "Black and White gap",
                               "hispanic_white_gap": "Hispanic and White gap"}),
    hide_index=True, width="stretch")

st.subheader("Adjusted approval rates by race")
st.image(str(config.FIGURES / "adjusted_approval_by_race.png"), width=900)
st.write("Adjusted rates give every applicant each race in turn, predict approval from "
         "model 3, and average the predictions, so the mix of income, debt to income and "
         "other factors is the same for every group.")

st.subheader("Odds ratios, model 3")
table = odds.drop(index="Intercept").rename(index=readable)
table = table.loc[sorted(table.index, key=sort_key)]
table.index.name = "Variable"
table = table.rename(columns={"odds_ratio": "Odds ratio", "ci_low": "95% CI low",
                              "ci_high": "95% CI high", "p_value": "p value"})
table["p value"] = table["p value"].map(lambda p: "<0.001" if p < 0.001 else f"{p:.3f}")
st.dataframe(table.style.format({"Odds ratio": "{:.3f}", "95% CI low": "{:.3f}",
                                 "95% CI high": "{:.3f}"}),
             width="stretch", height=35 * (len(table) + 1) + 3)
st.caption("Comparison groups: White applicants, income under $75K, DTI under 36%, "
           "LTV 80% or less, conventional loans. Odds ratios below 1 mean lower approval odds.")

with st.expander("Method and limitations"):
    st.markdown(
        "* Four nested logistic regressions with robust (HC1) standard errors.\n"
        "* Public HMDA data excludes credit scores, assets and employment history, so the "
        "remaining gap is a difference in outcomes after observable controls, not proof of "
        "discrimination.\n"
        "* Applications missing DTI or LTV (about 7%) are excluded; they were denied more "
        "often than the rest of the sample.\n"
        "* Code: [github.com/atklitejigu/hmda-2025-approval-model]"
        "(https://github.com/atklitejigu/hmda-2025-approval-model)")
