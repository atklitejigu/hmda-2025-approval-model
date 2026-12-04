"""Tests for the cleaning and modeling steps."""
import numpy as np
import pandas as pd
import pytest

from src import config
from src.clean import build_sample, dti_group
from src.model import FORMULAS, adjusted_rates
import statsmodels.formula.api as smf

needs_data = pytest.mark.skipif(not config.RAW.exists(),
                                reason="raw HMDA file not downloaded")


def test_dti_group_bins():
    assert dti_group("<20%") == "Under 36%"
    assert dti_group("30%-<36%") == "Under 36%"
    assert dti_group("40") == "36% to 43%"
    assert dti_group("43") == "36% to 43%"
    assert dti_group("47") == "44% to 49%"
    assert dti_group("50%-60%") == "50% to 60%"
    assert dti_group(">60%") == "Over 60%"
    assert pd.isna(dti_group("Exempt"))
    assert pd.isna(dti_group(np.nan))


@pytest.fixture(scope="module")
def sample():
    df, steps = build_sample()
    return df, dict(steps)


@needs_data
def test_sample_counts(sample):
    _, steps = sample
    assert steps["Raw applications"] == 89_928
    assert steps["Core sample"] == 35_040
    assert steps["Complete on all model variables"] <= steps["Race group known"]


@needs_data
def test_sample_coding(sample):
    df, _ = sample
    assert set(df["approved"].unique()) <= {0, 1}
    assert set(df["race_group"].unique()) <= set(config.RACE_ORDER)
    assert set(df["income_group"].astype(str).unique()) <= set(config.INCOME_ORDER)
    assert not df.isna().any().any()


@needs_data
def test_race_only_model_matches_raw_rates(sample):
    df, _ = sample
    result = smf.logit(FORMULAS["1. Race only"], data=df).fit(disp=False)
    adjusted = adjusted_rates(result, df)
    raw = df.groupby("race_group")["approved"].mean()
    for race in config.RACE_ORDER:
        assert abs(adjusted[race] - raw[race]) < 0.001
