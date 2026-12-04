"""Draft a plain-language summary of the model results with the Claude API.

Run once: python3 -m src.summarize
Reads the saved tables, writes outputs/summary.md, and flags any number
in the summary that does not appear in the tables or the prompt.
"""
import re

import pandas as pd
from anthropic import Anthropic
from dotenv import load_dotenv

from src import config

MODEL = "claude-sonnet-5-5"
OUT = config.ROOT / "outputs" / "summary.md"

PROMPT = """Write a short summary of these mortgage approval results for a general
reader with no statistics background.

Context: 2025 HMDA data for the Arlington, Alexandria, Reston metro division
(MSA/MD 11694); home purchase, first lien, principal residence applications.
Four nested logistic regression models add controls step by step. Adjusted
approval rates come from model 3. The Black and White gap falls by 4.8 points,
from 10.8 to 6.0, so model 3 explains 44% of it. Applications missing DTI or
LTV (about 7%) were excluded, and they were denied more often.

Rules:
1. Use only numbers that appear below, written exactly as given.
2. 150 to 200 words in three short paragraphs. No headings, no bullet points,
   no dashes of any kind, plain wording.
3. State that the remaining gap is a difference after observable controls, not
   proof of discrimination, because public HMDA data has no credit scores,
   assets or employment history.
4. Mention the excluded applications.

Model comparison (approval rates in percent, gaps in percentage points):
{comparison}

Model 3 odds ratios (comparison groups: White, income under $75K, DTI under
36%, LTV 80% or less, conventional loans):
{odds}
"""


def numbers_in(text, strip_commas=False):
    if strip_commas:
        text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def main():
    load_dotenv(config.ROOT / ".env")
    comparison = pd.read_csv(config.TABLES / "model_comparison.csv")
    comparison = comparison.round(1).assign(pseudo_r2=comparison["pseudo_r2"].round(3))
    odds = pd.read_csv(config.TABLES / "odds_ratios_model3.csv", index_col=0).round(3)
    prompt = PROMPT.format(comparison=comparison.to_csv(index=False), odds=odds.to_csv())

    reply = Anthropic().messages.create(
        model=MODEL, max_tokens=4000, messages=[{"role": "user", "content": prompt}])
    text = "".join(b.text for b in reply.content if b.type == "text").strip()
    OUT.write_text(text + "\n")
    print(text, "\n")

    unmatched = numbers_in(text, strip_commas=True) - numbers_in(prompt)
    if unmatched:
        print("CHECK: these numbers are not in the tables:", sorted(unmatched))
    else:
        print("All numbers match the tables.")
    print(f"Saved {OUT.relative_to(config.ROOT)}")


if __name__ == "__main__":
    main()
