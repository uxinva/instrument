"""Extract the publishable records of the literature search (step 01) from the team spreadsheets.

Inputs (restricted, never committed), in phase1-item-development/restricted-data/team-sheets/,
listed with their checksums in restricted-data/MANIFEST.csv:
    VisWeekNumPapersUXandVA.xlsx      search results, IEEE VIS conference papers (VAST, InfoVis, SciVis, Vis)
    VisJournalNumPapersUXandVA.xlsx   search results, TVCG papers presented at IEEE VIS
    EuroVisNumPapersUXandVA.xlsx      search results, EuroVis
    BelivNumPapersUXandVA.xlsx        search results, BELIV
        each with one sheet of papers found by the UX search string ("...UX") and one of papers
        that mention "visual analytics" ("...VA"), both produced by the search script
    UX_studies_in_VA_papers.xlsx      screening and term extraction (sheets "Vast Papers", "BelivUXVA",
                                      "Journal Papers", "Meta Papers"), calibration samples ("Eliane",
                                      "Petra", "Emanuele"), terms by theme ("TotalTermsByTheme")
    Items Historic.xlsx               sheet "P3<>P0+P1+P2": the 2,072 extracted terms reclassified by the LLM

Outputs (committed), in phase1-item-development/data/raw/:
    literature-search-hits.csv       one row per paper found by the UX search string: forum, venue, year,
                                     title, DOI, mentions_va (also found by the "visual analytics" search)
    literature-screening.csv         one row per paper of the screening sheets: source, venue, year, title, DOI, decision (included,
                                     excluded, meta paper, heuristic, not screened),
                                     exclusion criterion, number of participants
    literature-calibration.csv       decisions of the researchers on the calibration sample
    literature-terms-by-theme.csv    term occurrences per theme and source (team table "TotalTermsByTheme")
    literature-p3-term-sources.csv   for each of the 2,072 terms of pool P3, the sheet (source) it was extracted from

Abstracts, extracted excerpts, extracted terms and paper texts are not copied (copyright).

Run from the repository root:
    python phase1-item-development/data/prepare_literature.py
"""

from __future__ import annotations

import re
import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import restricted_data  # noqa: E402  (repository root)

warnings.filterwarnings("ignore", category=UserWarning)  # openpyxl: data validation extensions

PHASE_DIR = Path(__file__).resolve().parent.parent
SHEETS = PHASE_DIR / "restricted-data" / "team-sheets"
RAW_DIR = PHASE_DIR / "data" / "raw"

# forum: (workbook, sheet with the UX search results, sheet with the VA search results, column of the
# file path in the VA sheet, header row of the VA sheet)
SEARCH = {
    "IEEE VIS conference": ("VisWeekNumPapersUXandVA.xlsx", "VisWeekUX", "VisWeekVA", "path", 0),
    "IEEE VIS journal (TVCG)": ("VisJournalNumPapersUXandVA.xlsx", "VisJournalUX", "VisJournalVA", "path", 0),
    "EuroVis": ("EuroVisNumPapersUXandVA.xlsx", "EuroVisUX", "EuroVisVA", 0, None),
    "BELIV": ("BelivNumPapersUXandVA.xlsx", "BelivUX", "BelivVA", 2, None),
}
VENUE_NAMES = {"vast": "VAST", "infovis": "InfoVis", "scivis": "SciVis", "vis": "Vis", "tvcg": "TVCG",
               "beliv": "BELIV", "eurovis": "EuroVis", "eurorv": "EuroRV3", "vissym": "VisSym",
               "vmls": "VMLS", "trustvis": "TrustVis", "visgap": "VisGap"}

# Screening sheets of UX_studies_in_VA_papers: sheet -> source label
SCREENING = {"Vast Papers": "VAST", "BelivUXVA": "BELIV", "Journal Papers": "IEEE VIS journal (TVCG)"}
DECISIONS = {"included": "included", "include": "included", "excluded": "excluded", "exclude": "excluded",
             "meta paper": "meta paper", "heuristic": "heuristic", "heuristics": "heuristic"}
TERM_SHEETS = ["Vast Papers", "BelivUXVA", "Journal Papers", "Meta Papers"]
# Decisions missing in the copy of the control sheet (sheet "Journal Papers", no. 61 and 72-77, the last
# papers of the list), screened by Eliane on 2026-11-30 from the full texts. Applied by DOI so that the
# recorded copy of the sheet stays unchanged. The terms of no. 76 and 77 were not extracted (pool P3 had
# already been built). Each entry: decision, exclusion criterion (as worded in the sheet), participants.
FIVE_OR_LESS = "The study involve the feedback of five or less participants."
DECISION_CORRECTIONS = {
    "10.1109/tvcg.2020.2977634": ("included", "", 14),            # no. 61, terms extracted, decision missing
    "10.1109/tvcg.2021.3071387": ("excluded", FIVE_OR_LESS, 4),    # no. 72 VisCas: 4 domain experts
    "10.1109/tvcg.2021.3074010": ("excluded", FIVE_OR_LESS, 5),    # no. 73 HFLens: experts E.1-E.5
    "10.1109/tvcg.2021.3076222": ("excluded", "The study did not involve users.", 0),  # no. 74 Nebula
    "10.1109/tvcg.2021.3076749": ("excluded", FIVE_OR_LESS, 5),    # no. 75 DRLIVE: experts E1-E5
    "10.1109/tvcg.2021.3085751": ("included", "", 24),            # no. 76 user study, 24 participants
    "10.1109/tvcg.2021.3086414": ("included", "", 23),            # no. 77 HisVA, studies with 7 + 16
}
# Papers of a screening sheet without a decision get "not screened" (none after these corrections).


def norm_path(s) -> str:
    return re.sub(r"[\\/]+", "/", str(s)).strip().lower()


def norm_text(s) -> str:
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def year_of(path, year) -> float | None:
    """Year column, or the year in the folder name of the file (e.g. 'InfoVis-1995', 'eurovis2018')."""
    try:
        y = int(float(year))
        if 1985 <= y <= 2030:
            return y
    except (TypeError, ValueError):
        pass
    m = re.findall(r"(?<!\d)(19[89]\d|20[0-3]\d)(?!\d)", str(path))
    return int(m[0]) if m else None


def doi_of(s) -> str:
    m = re.search(r"10\.\d{4,}/\S+", str(s))
    return m.group(0).rstrip(".;,").lower() if m else ""


def search_hits() -> pd.DataFrame:
    rows = []
    for forum, (book, ux, va, va_col, va_header) in SEARCH.items():
        path = restricted_data.require(PHASE_DIR, f"team-sheets/{book}")
        u = pd.read_excel(path, sheet_name=ux)
        u = u[u["path"].astype(str).str.contains("Proceedings", case=False)]
        v = pd.read_excel(path, sheet_name=va, header=va_header)
        va_paths = set(v[va_col].dropna().map(norm_path))
        for _, r in u.iterrows():
            rows.append({"forum": forum,
                         "venue": VENUE_NAMES.get(str(r["conference"]).strip().lower(), str(r["conference"]).strip()),
                         "year": year_of(r["path"], r["year"]), "title": str(r["title"]).strip(),
                         "doi": doi_of(r["doi link"]), "mentions_va": norm_path(r["path"]) in va_paths})
    df = pd.DataFrame(rows)
    df["year"] = df["year"].astype("Int64")
    return df


def screening() -> tuple[pd.DataFrame, pd.DataFrame]:
    book = restricted_data.require(PHASE_DIR, "team-sheets/UX_studies_in_VA_papers.xlsx")
    rows = []
    for sheet, source in SCREENING.items():
        d = pd.read_excel(book, sheet_name=sheet)
        d = d[d["title"].notna()]
        for _, r in d.iterrows():
            dec = str(r["Paper shoud be included/excluded"]).strip().lower()
            n = pd.to_numeric(r.get("Number of participants"), errors="coerce")
            rows.append({"source": source, "venue": VENUE_NAMES.get(str(r["conference"]).strip().lower(),
                                                                    str(r["conference"]).strip()),
                         "year": year_of(r.get("path"), r.get("year")), "title": str(r["title"]).strip(),
                         "doi": doi_of(r.get("DOI")) or doi_of(r.get("doi link")),
                         "decision": DECISIONS.get(dec, "not screened" if dec in ("nan", "") else dec),
                         "exclusion_criterion": "" if pd.isna(r["Exclusion Criteria"]) else str(r["Exclusion Criteria"]).strip(),
                         "n_participants": n})
    scr = pd.DataFrame(rows)
    for doi, (decision, criterion, n) in DECISION_CORRECTIONS.items():
        hit = scr["doi"] == doi
        if hit.sum() != 1:
            sys.exit(f"DECISION_CORRECTIONS: {doi} not found once in the screening sheets.")
        if scr.loc[hit, "decision"].iloc[0] not in ("not screened", decision):
            sys.exit(f"DECISION_CORRECTIONS: {doi} has another decision in the control sheet; check it.")
        scr.loc[hit, ["decision", "exclusion_criterion", "n_participants"]] = [decision, criterion, n]
    scr["year"] = scr["year"].astype("Int64")
    scr["n_participants"] = scr["n_participants"].astype("Int64")

    # Calibration: the same papers decided by more than one researcher
    cal = {}
    for who in ("Eliane", "Petra", "Emanuele"):
        d = pd.read_excel(book, sheet_name=who)
        d = d[d["Title"].notna()]
        for t, x in zip(d["Title"], d["Paper shoud be included/excluded"]):
            key = norm_text(t)[:80]
            cal.setdefault(key, {"title": str(t).strip()})
            v = str(x).strip().lower()
            cal[key][f"decision_{who.lower()}"] = ("" if v in ("nan", "") else
                                                  "included" if v.startswith(("incl", "inlc")) else
                                                  "excluded" if v.startswith("excl") else v)
    calib = pd.DataFrame(cal.values())
    return scr, calib


def terms() -> tuple[pd.DataFrame, pd.DataFrame]:
    book = restricted_data.require(PHASE_DIR, "team-sheets/UX_studies_in_VA_papers.xlsx")
    t = pd.read_excel(book, sheet_name="TotalTermsByTheme", header=None).dropna(how="all").dropna(axis=1, how="all")
    t = t.iloc[:, :5]  # theme, total, VAST, BELIV, journal papers (the "Vis Week" column is empty)
    t.columns = ["theme", "total", "VAST", "BELIV", "IEEE VIS journal (TVCG)"]
    t = t[t["theme"].astype(str).str.lower() != "themes"].reset_index(drop=True)
    for c in t.columns[1:]:
        t[c] = pd.to_numeric(t[c], errors="coerce").fillna(0).astype(int)

    # Source of each P3 term: the sheet in which its excerpt (or, when the excerpt is short, the term) occurs
    blobs = {s: norm_text(" ".join(str(x) for x in pd.read_excel(book, sheet_name=s, header=None).values.ravel()))
             for s in TERM_SHEETS}
    hist = restricted_data.require(PHASE_DIR, "team-sheets/Items Historic.xlsx")
    p3 = pd.read_excel(hist, sheet_name="P3<>P0+P1+P2", header=0)
    p3 = p3[p3.iloc[:, 1].notna()]
    out = []
    for term_id, term, phrase in zip(p3.iloc[:, 1], p3.iloc[:, 2], p3.iloc[:, 3]):
        key = norm_text(phrase)[:60]
        by = "excerpt"
        if len(key) < 15:
            key, by = norm_text(term), "term"
        found = [s for s, b in blobs.items() if key and key in b]
        if int(term_id) == 62 and str(term).strip().lower() == "awareness":
            term_id = 662  # typo in the team sheet: term 662 ("awareness") carries the ID 62
        out.append({"term_id": int(term_id), "source_sheet": found[0] if found else "not found", "matched_by": by})
    return t, pd.DataFrame(out)


JOURNAL = "IEEE VIS journal (TVCG)"


def journal_years(df: pd.DataFrame, forum_col: str) -> pd.DataFrame:
    """TVCG papers presented at IEEE VIS: one venue, and the year of the TVCG DOI (10.1109/tvcg.YYYY.*).

    The result list keeps them in two NAS folders, "TVCG-up-to-2021" (sheet value "TVCG", year 2021 for all) and
    "2022-journal-talks" (sheet value "Vis"); both hold TVCG papers presented at VIS, so the folder is not a venue.
    """
    j = df[forum_col] == JOURNAL
    doi_year = pd.to_numeric(df["doi"].astype(str).str.extract(r"tvcg\.(\d{4})\.")[0], errors="coerce")
    df.loc[j, "venue"] = "TVCG"
    df.loc[j & doi_year.notna(), "year"] = doi_year[j & doi_year.notna()]
    return df


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    hits = journal_years(search_hits(), "forum")
    hits.to_csv(RAW_DIR / "literature-search-hits.csv", index=False)
    print(f"literature-search-hits.csv: {len(hits)} papers found by the UX search, {int(hits['mentions_va'].sum())} also mention VA")
    scr, calib = screening()
    scr = journal_years(scr, "source")
    scr.to_csv(RAW_DIR / "literature-screening.csv", index=False)
    calib.to_csv(RAW_DIR / "literature-calibration.csv", index=False)
    print(f"literature-screening.csv: {len(scr)} papers ({int((scr.decision != 'not screened').sum())} screened); literature-calibration.csv: {len(calib)} papers")
    theme, p3 = terms()
    theme.to_csv(RAW_DIR / "literature-terms-by-theme.csv", index=False)
    p3.to_csv(RAW_DIR / "literature-p3-term-sources.csv", index=False)
    print(f"literature-terms-by-theme.csv: {len(theme)} themes; literature-p3-term-sources.csv: {len(p3)} terms, "
          f"{int((p3['source_sheet'] == 'not found').sum())} not traced")


if __name__ == "__main__":
    main()
