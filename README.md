# How Much of the Mortgage Approval Gap Do Underwriting Factors Explain? 2025 HMDA, Arlington, Alexandria, Reston Division

**Live app:** https://hmda-2025-approval-model.streamlit.app

Logistic regression analysis of 2025 Home Mortgage Disclosure Act (HMDA) data for the Arlington, Alexandria, Reston metropolitan division (MSA/MD 11694). It follows the descriptive dashboard in [hmda-2025-approval-disparities](https://github.com/atklitejigu/hmda-2025-approval-disparities) and asks how much of the racial gap in approval rates remains after controlling for the underwriting factors public HMDA data records.

## Key findings

![Approval gap by model](outputs/figures/gap_by_model.png)

| Model | Controls | Black and White gap | Hispanic and White gap |
|---|---|---|---|
| 1 | Race only | 10.8 points | 5.8 points |
| 2 | + Income | 9.8 points | 3.9 points |
| 3 | + DTI, LTV, loan size, loan type | 6.0 points | 2.2 points |
| 4 | + Race x income interaction | 6.0 points | 2.4 points |

* Income alone explains about 1 point of the 10.8 point Black and White gap.
* Debt to income, loan to value, loan size and loan type explain another 3.8 points. Together, observable factors explain about 45% of the Black and White gap and about 60% of the Hispanic and White gap.
* A 6.0 point gap remains after all available controls: adjusted approval of 95.2% for White applicants compared with 89.3% for Black applicants.
* In model 3, Black applicants have about one third the odds of approval of White applicants (odds ratio 0.33, 95% CI 0.28 to 0.39).
* Debt to income works like a threshold: little effect up to 49%, then sharply lower approval odds at 50% to 60% (0.16) and above 60% (0.01).

![Adjusted approval by race](outputs/figures/adjusted_approval_by_race.png)

## Data

* Source: FFIEC HMDA Data Browser, 2025, MSA/MD 11694, action taken 1, 2 and 3
* Core sample: home purchase, first lien, principal residence (35,040 applications)
* Model sample: White, Black, Asian, Hispanic or Latino and joint applicants with complete income, debt to income and loan to value (27,527 applications)

## Method

* Outcome: approved (originated or approved but not accepted) = 1, denied = 0
* Four nested logistic regressions with robust (HC1) standard errors
* Adjusted approval rates: every applicant in the sample is assigned each race in turn, approval is predicted from the model, and the predictions are averaged. This holds the mix of income, debt to income and other factors the same across groups.
* White applicants and applicants earning under $75,000 are the comparison groups

## Limitations

* Public HMDA data excludes credit scores, assets and employment history, so the remaining gap is a difference in outcomes after observable controls, not proof of discrimination.
* Applications missing debt to income or loan to value (about 7% of the race known sample) are excluded. These applications were denied more often, so approval rates in the model sample are slightly higher than in the full sample.
* Results describe one metropolitan division in one year.

## Project structure

```
hmda-2025-approval-model/
  src/config.py      paths and settings
  src/clean.py       builds the model sample
  src/model.py       four logistic models and adjusted approval rates
  src/charts.py      figures
  tests/             pytest checks for cleaning and modeling
  outputs/tables/    model comparison and odds ratios
  outputs/figures/   charts
```

## How to run

1. Download the raw file from the FFIEC HMDA Data Browser (2025, MSA/MD 11694, action taken 1, 2 and 3) and save it as `data/raw/HMDA_2025_MSA_11694_Raw.csv`
2. Install packages: `pip install -r requirements.txt`
3. Run the pipeline from the project folder:

```bash
python -m src.clean
python -m src.model
python -m src.charts
python -m pytest -q
```

## Tools

Python (pandas, NumPy, statsmodels, Matplotlib), pytest

## Interactive app

`app.py` is a Streamlit app that presents the results: the raw and adjusted gaps, both charts, the model comparison table and the model 3 odds ratios with plain labels. It reads only the saved files in `outputs/`, so it runs without the raw HMDA file once the pipeline has been run.

```bash
pip3 install -r requirements.txt
streamlit run app.py
```

The app opens at `localhost:8501`.

## Related project

[Disparities in Mortgage Approval Rates: 2025 HMDA, Arlington, Alexandria, Reston Division](https://github.com/atklitejigu/hmda-2025-approval-disparities) describes the same 2025 data in a Tableau dashboard ([live dashboard](https://public.tableau.com/app/profile/atklit.ejigu/viz/2025ApprovalDiparity)), with approval rates by race, income and age. This repo asks how much of those gaps remain after underwriting controls.

## Plain-language summary

`src/summarize.py` sends the two result tables to the Claude API and saves a short summary for general readers to `outputs/summary.md`, which the app displays. The prompt requires the model to use only numbers from the tables and to state that the remaining gap is not proof of discrimination. The script then checks every number in the reply against the tables and flags any that do not match. It runs once, offline, so the API key stays local and the published text is reviewed before release.

```bash
echo "ANTHROPIC_API_KEY=your_key" > .env   # .env is git ignored
python3 -m src.summarize
```
