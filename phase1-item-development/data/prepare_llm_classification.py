"""Extract the publishable records of the LLM classification of the literature terms (pool P3).

In June 2025 the 2,072 terms extracted in the literature review were classified by a large language model
(Gemini, institutional license) into the topic-concepts of P0+P1+P2. The model received the prompt, the list of
topics and concepts with an example statement for each, the definitions of some topics, and the terms with the
excerpts of the papers in which they appear. A second run on the first terms checked the reliability of the
classification, and one researcher reviewed part of the classification manually.

Inputs (restricted, never committed), in phase1-item-development/restricted-data/llm-classification/,
listed with their checksums in restricted-data/MANIFEST.csv:
    250621PromptComplete2000terms.docx       the prompt (in Portuguese)
    TopicsConcepts.txt                       topics, concepts and example statements given to the model
    ConceptsDefinition.txt                   definitions of topics given to the model
    TermsLiterature.txt                      the terms with their excerpts (copyrighted: not published)
    250622AnalysisOfTermsLiterature400.xlsx  sheet "P3 TopicsConcepts": first run (topic, concept, justification,
                                             new topic or concept), manual review and final classification
    Comp2runs.csv                            second run (verification)

Outputs (committed):
    data/raw/literature-llm-classification.csv   one row per term: term ID, term, original theme of the
                                                 literature review, first run, manual review, final classification
    data/raw/literature-llm-run2.csv             one row per term of the second run
    data/raw/literature-term-papers.csv          the paper of each term (title or reference, venue, year, DOI);
                                                 DOI, venue and year from data/raw/literature-screening.csv
                                                 (run data/prepare_literature.py first)
    01_literature-search/llm-classification/topics-concepts.csv     input list given to the model
    01_literature-search/llm-classification/concepts-definition.csv input definitions given to the model; the
                                                 definitions longer than 300 characters (passages quoted from papers
                                                 and web pages) are withheld and flagged

The excerpts of the papers are not copied (copyright). The justifications written by the model are copied; none
of them repeats eight or more consecutive words of an excerpt (checked when this script was written).

Run from the repository root:
    python phase1-item-development/data/prepare_llm_classification.py
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import restricted_data  # noqa: E402  (repository root)

warnings.filterwarnings("ignore", category=UserWarning)  # openpyxl: data validation extensions

PHASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PHASE_DIR / "data" / "raw"
LLM_DIR = PHASE_DIR / "01_literature-search" / "llm-classification"
SRC = "llm-classification"
MAX_DEFINITION = 300  # characters; longer definitions are quotations of papers and web pages

# Columns of sheet "P3 TopicsConcepts" (header names of the team sheet)
COLS = {"Term ID": "term_id", "AI INPUT - Term selected": "term", "Lit Rev - Extracted terms": "term_extracted",
        "Lit Rev Theme (Original Classification)": "original_theme", "AI Topic": "run1_topic",
        "AI Concept": "run1_concept", "AI Justification": "run1_justification", "AI New Topic": "run1_new_topic",
        "AI New Concept": "run1_new_concept", "P3 Eliane Status": "review_status",
        "P3 Eliane´s Topic-Concept": "review_topic_concept", "Final Classification": "final_topic_concept"}


def clean(s):
    if pd.isna(s):
        return ""
    return str(s).strip()


def concept(s) -> str:
    """The model's output marks a topic-level item as "_Topic"; the team sheets use "__"."""
    s = clean(s)
    return "__" if s == "_Topic" else s


def run1() -> pd.DataFrame:
    path = restricted_data.require(PHASE_DIR, f"{SRC}/250622AnalysisOfTermsLiterature400.xlsx")
    d = pd.read_excel(path, sheet_name="P3 TopicsConcepts")
    d.columns = [str(c).strip() for c in d.columns]
    missing = [c for c in COLS if c not in d.columns]
    if missing:
        sys.exit(f"Columns not found in sheet 'P3 TopicsConcepts': {missing}")
    d = d[list(COLS)].rename(columns=COLS)
    d = d[pd.to_numeric(d["term_id"], errors="coerce").notna()].copy()
    d["term_id"] = d["term_id"].astype(float).astype(int)
    if d["term_id"].duplicated().any():
        sys.exit(f"Duplicated term IDs: {sorted(d.loc[d['term_id'].duplicated(), 'term_id'])}")
    for c in d.columns:
        if c != "term_id":
            d[c] = d[c].map(clean)
    d["term"] = [t or e for t, e in zip(d["term"], d["term_extracted"])]
    d["run1_concept"] = d["run1_concept"].map(concept)
    d["review_status"] = d["review_status"].replace({"OK New concept/topic": "OK new concept/topic"})
    return d.drop(columns="term_extracted").sort_values("term_id").reset_index(drop=True)


def run2() -> pd.DataFrame:
    path = restricted_data.require(PHASE_DIR, f"{SRC}/Comp2runs.csv")
    d = pd.read_csv(path)
    d = d[pd.to_numeric(d["Term ID"], errors="coerce").notna()].copy()
    out = pd.DataFrame({"term_id": d["Term ID"].astype(float).astype(int), "term": d["Term selected"].map(clean),
                        "topic": d["Topic"].map(clean), "concept": d["Concept"].map(concept),
                        "justification": d["Justification"].map(clean), "new_topic": d["New Topic"].map(clean),
                        "new_concept": d["New Concept"].map(clean)})
    return out.sort_values("term_id").reset_index(drop=True)


def term_papers() -> pd.DataFrame:
    """Paper of each term: in sheet "P3 TopicsConcepts" the title is written on the first term of each paper."""
    import re
    path = restricted_data.require(PHASE_DIR, f"{SRC}/250622AnalysisOfTermsLiterature400.xlsx")
    x = pd.read_excel(path, sheet_name="P3 TopicsConcepts")
    x = x[x["Term ID"].notna()].copy()
    header = x["Lit Rev paper"].astype(str).str.fullmatch(r"\s*BELIV PAPERS\s*")  # section row, no term
    x["paper"] = x["Lit Rev paper"].where(~header).ffill().map(lambda t: " ".join(str(t).split()) if pd.notna(t) else "")
    x.loc[header, "paper"] = ""
    norm = lambda t: re.sub(r"[^a-z0-9]", "", str(t).lower())  # noqa: E731
    scr = pd.read_csv(RAW_DIR / "literature-screening.csv")
    scr = scr.assign(key=scr["title"].map(norm)).drop_duplicates("key").set_index("key")
    rows = []
    for tid, paper in zip(x["Term ID"].astype(int), x["paper"]):
        k = norm(paper)
        hit = scr.loc[k] if k in scr.index else None
        rows.append({"term_id": tid, "paper": paper,
                     "venue": "" if hit is None else hit["venue"], "year": "" if hit is None else str(int(hit["year"])),
                     "doi": "" if hit is None or pd.isna(hit["doi"]) else hit["doi"],
                     "kind": "screened paper" if hit is not None else "meta-paper or reference"})
    return pd.DataFrame(rows)


def inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    tc = pd.read_csv(restricted_data.require(PHASE_DIR, f"{SRC}/TopicsConcepts.txt"))
    tc.columns = ["item", "topic", "concept", "statement"]
    tc = tc.map(clean)
    tc["concept"] = tc["concept"].map(concept)
    cd = pd.read_csv(restricted_data.require(PHASE_DIR, f"{SRC}/ConceptsDefinition.txt"))
    cd = cd.iloc[:, :4]
    cd.columns = ["coder", "topic", "definition", "source"]
    cd = cd.map(clean)
    # Several definitions are long passages copied from papers and web pages; only short definitions (dictionary
    # entries and the like, with their source) are published, the others stay in the restricted copy.
    long = cd["definition"].str.len() > MAX_DEFINITION
    cd["definition_withheld"] = long.map({True: "yes", False: ""})
    cd.loc[long, "definition"] = ""
    return tc, cd


def main() -> None:
    restricted_data.require(PHASE_DIR, f"{SRC}/250621PromptComplete2000terms.docx")
    restricted_data.require(PHASE_DIR, f"{SRC}/TermsLiterature.txt")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    LLM_DIR.mkdir(parents=True, exist_ok=True)
    r1, r2 = run1(), run2()
    r1.to_csv(RAW_DIR / "literature-llm-classification.csv", index=False)
    r2.to_csv(RAW_DIR / "literature-llm-run2.csv", index=False)
    tp = term_papers()
    tp.to_csv(RAW_DIR / "literature-term-papers.csv", index=False)
    print(f"literature-term-papers.csv: {len(tp)} terms, {tp['paper'].nunique()} papers, "
          f"{(tp.drop_duplicates('paper')['kind'] == 'screened paper').sum()} matched to the screening")
    tc, cd = inputs()
    tc.to_csv(LLM_DIR / "topics-concepts.csv", index=False)
    cd.to_csv(LLM_DIR / "concepts-definition.csv", index=False)

    # Consistency with pool P3 as recorded in Items Historic (data/raw/source-p3-literature.csv)
    p3_file = RAW_DIR / "source-p3-literature.csv"
    if p3_file.exists():
        p3 = pd.read_csv(p3_file).fillna("")
        m = r1.merge(p3[["term_id", "final_topic_concept"]], on="term_id", how="inner", suffixes=("", "_p3"))
        diff = int((m["final_topic_concept"] != m["final_topic_concept_p3"].astype(str)).sum())
        print(f"Final classification compared with source-p3-literature.csv: {len(m)} terms, {diff} different")
    print(f"literature-llm-classification.csv: {len(r1)} terms; reviewed manually: "
          f"{int((r1['review_status'] != '').sum())}")
    print(f"literature-llm-run2.csv: {len(r2)} terms (IDs {r2['term_id'].min()}-{r2['term_id'].max()})")
    print(f"topics-concepts.csv: {len(tc)} rows; concepts-definition.csv: {len(cd)} rows")


if __name__ == "__main__":
    main()
