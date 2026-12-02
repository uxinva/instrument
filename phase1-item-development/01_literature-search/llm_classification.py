"""Reliability and manual review of the LLM classification of the literature terms (pool P3).

Reads (anonymised, from data/prepare_llm_classification.py):
    data/raw/literature-llm-classification.csv   first run, manual review and final classification
    data/raw/literature-llm-run2.csv             second run
Writes, to 01_literature-search/output/:
    llm-run-agreement.csv        terms classified in both runs and how many received the same topic and concept
    llm-run-differences.csv      the terms whose classification differs between the runs
    llm-manual-review.csv        manual review: number of terms per review status
    llm-review-by-theme.csv      terms reviewed per original theme of the literature review
    llm-review-changes.csv       terms whose classification the reviewer changed: same topic or another topic

A term is compared between runs when both runs gave it a topic and its input term is not empty.

Run from the repository root:
    python phase1-item-development/01_literature-search/llm_classification.py [--check]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

STEP_DIR = Path(__file__).resolve().parent
RAW = STEP_DIR.parent / "data" / "raw"
OUT = STEP_DIR / "output"

# Values recorded during the review (sheet "250622AnalysisOfTermsLiterature400", columns "Validation Compare 2
# runs results" and "P3 Eliane Status")
EXPECTED = {"terms": 2073, "run2 terms": 891, "reviewed": 862, "OK related": 568, "OK changed": 211}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the values recorded during the review")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)

    r1 = pd.read_csv(RAW / "literature-llm-classification.csv", keep_default_na=False)
    r2 = pd.read_csv(RAW / "literature-llm-run2.csv", keep_default_na=False)

    # Reliability: the two runs
    m = r1.merge(r2, on="term_id", suffixes=("", "_run2"))
    m["empty_input"] = (m["term"] == "") | (m["run1_topic"].str.lower() == "empty")
    m["classified_both"] = (m["run1_topic"] != "") & (m["topic"] != "")
    m["same_topic"] = m["run1_topic"] == m["topic"]
    m["same_topic_concept"] = m["same_topic"] & (m["run1_concept"] == m["concept"])
    comp = m[m["classified_both"] & ~m["empty_input"]]
    agree = pd.DataFrame([{
        "terms_in_run2": len(r2), "term_ids": f"{r2['term_id'].min()}-{r2['term_id'].max()}",
        "compared": len(comp), "excluded_empty_input": int((m["classified_both"] & m["empty_input"]).sum()),
        "excluded_not_classified": int((~m["classified_both"]).sum()),
        "same_topic": int(comp["same_topic"].sum()), "same_topic_and_concept": int(comp["same_topic_concept"].sum())}])
    agree.to_csv(OUT / "llm-run-agreement.csv", index=False)
    m[~m["same_topic_concept"]][["term_id", "term", "run1_topic", "run1_concept", "topic", "concept"]] \
        .rename(columns={"topic": "run2_topic", "concept": "run2_concept"}) \
        .to_csv(OUT / "llm-run-differences.csv", index=False)

    # Validity: manual review
    rev = r1[r1["review_status"] != ""]
    status = rev["review_status"].value_counts().rename_axis("review_status").reset_index(name="terms")
    status.to_csv(OUT / "llm-manual-review.csv", index=False)
    by_theme = (r1.assign(reviewed=r1["review_status"] != "")
                .groupby("original_theme").agg(terms=("term_id", "size"), reviewed=("reviewed", "sum"))
                .sort_values("terms", ascending=False).reset_index())
    by_theme.to_csv(OUT / "llm-review-by-theme.csv", index=False)
    ch = rev[(rev["review_status"] == "OK changed") & (rev["review_topic_concept"] != "")].copy()
    ch["review_topic"] = ch["review_topic_concept"].str.split("-", n=1).str[0].str.strip()
    ch["change"] = ["concept only (same topic)" if a == b else "other topic"
                    for a, b in zip(ch["review_topic"], ch["run1_topic"])]
    changes = ch["change"].value_counts().rename_axis("change").reset_index(name="terms")
    changes.loc[len(changes)] = ["no new topic-concept recorded",
                                 int(((rev["review_status"] == "OK changed") & (rev["review_topic_concept"] == "")).sum())]
    changes.to_csv(OUT / "llm-review-changes.csv", index=False)
    final_differs = int((r1["final_topic_concept"] != (r1["run1_topic"] + "-" + r1["run1_concept"])).sum())

    print(agree.to_string(index=False))
    print()
    print(status.to_string(index=False))
    print()
    print(changes.to_string(index=False))
    print()
    print(by_theme.to_string(index=False))
    print(f"\nFinal classification different from the first run: {final_differs} of {len(r1)} terms")

    if args.check:
        got = {"terms": len(r1), "run2 terms": len(r2), "reviewed": len(rev),
               "OK related": int((rev["review_status"] == "OK related").sum()),
               "OK changed": int((rev["review_status"] == "OK changed").sum())}
        bad = {k: (got[k], v) for k, v in EXPECTED.items() if got[k] != v}
        if bad:
            sys.exit(f"--check: differences (got, expected): {bad}")
        print("--check: counts agree with the values recorded during the review.")


if __name__ == "__main__":
    main()
