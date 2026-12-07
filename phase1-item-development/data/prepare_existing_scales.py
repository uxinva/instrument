"""Extract the team's assessment of existing UX questionnaires from the team spreadsheet.

Input (Google Sheet downloaded as .xlsx into phase1-item-development/restricted-data/team-sheets/,
listed with its checksum in restricted-data/MANIFEST.csv; not versioned):
    Items from other UX scales.xlsx   Google Sheet "Items from other UX scales"
                                      (Drive 19SwnrFm0--R8wfvvqpJ8RSgo3Qj6HuFP-7o-IQ4cKvQ, May 2024 onwards)

Outputs (committed), in phase1-item-development/data/raw/:
    existing-scales-ratings.csv   sheet "All Scales Topics Relevance": one row per (questionnaire, factor)
                                  as written in the sheet: number of item rows, the relevance judgement of
                                  each of the five researchers (A = Anne-Flore, F = Florent, EL = Eliane,
                                  EM = Emanuele, P = Petra), the consensus (column "Factor  Classification")
                                  and the discussion mark (column "Discussion")
    existing-scales-themes.csv    sheet "Themes - final (2024)" (final version of the theme consolidation;
                                  named "Sheet21" until 2026-12-07): one row per
                                  theme, main factor and contributing source: a questionnaire factor or a
                                  visualization heuristic / guideline
    existing-scales-theme-mapping.csv  sheet "Themes - Scales analysis" (the mapping study behind the themes;
                                  named "Themes Consolidation" until 2026-12-07): one row per theme, main
                                  factor and corresponding element, i.e. the factor of each questionnaire or
                                  the element of each visualization heuristic set mapped to that main factor.
                                  The working definitions and observations of the team are not copied
                                  (they quote other sources); flags say whether a row has them

Rows without a factor name (items whose factor cell is empty) are kept with factor = "" so that the
step script can report them; it decides what counts as a factor. The item texts of the
questionnaires, the comments and the justifications are not copied (item texts are copyrighted and
the comments quote them).

Run from the repository root:
    python phase1-item-development/data/prepare_existing_scales.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import restricted_data  # noqa: E402  (repository root)

PHASE_DIR = Path(__file__).resolve().parent.parent
SHEET_FILE = "Items from other UX scales.xlsx"
XLSX = PHASE_DIR / "restricted-data" / "team-sheets" / SHEET_FILE
RAW_DIR = PHASE_DIR / "data" / "raw"

THEMES_SHEET = "Themes - final (2024)"  # renamed from "Sheet21" on 2026-12-07
MAPPING_SHEET = "Themes - Scales analysis"  # renamed from "Themes Consolidation" on 2026-12-07
RATERS = ["A", "F", "EL", "EM", "P"]  # column headers of the five researchers in the sheet

# Sheet "Themes - final (2024)": header row 3 holds the questionnaire names; each questionnaire uses two columns
# (name, factor) and the header sits above the factor column. Columns 40-45 hold the visualization
# heuristics and guidelines, one column each. Zero-based column indexes.
THEME_COL, MAIN_FACTOR_COL, MAIN_SOURCE_COL = 0, 1, 2
HEURISTIC_COLS = range(40, 46)


def text(v) -> str:
    return "" if v is None or (isinstance(v, float) and pd.isna(v)) else re.sub(r"\s+", " ", str(v)).strip()


def ratings() -> pd.DataFrame:
    d = pd.read_excel(XLSX, sheet_name="All Scales Topics Relevance", header=0, dtype=object)
    d.columns = [text(c) for c in d.columns]
    d = d[d["Scale"].map(text) != ""].copy()
    d["questionnaire"] = d["Scale"].map(text)
    d["factor"] = d["Factors (subscales)"].map(text)
    out = []
    # A factor's judgements are written on its first item row; later rows are empty.
    for (q, f), x in d.groupby(["questionnaire", "factor"], sort=False):
        first = lambda col: next((text(v) for v in x[col] if text(v)), "")  # noqa: E731
        row = {"questionnaire": q, "factor": f, "item_rows": len(x)}
        row.update({f"rating_{r}": first(r) for r in RATERS})
        row["consensus"] = first("Factor Classification")
        row["discussion"] = first("Discussion")
        out.append(row)
    return pd.DataFrame(out)


def themes() -> pd.DataFrame:
    import openpyxl
    ws = openpyxl.load_workbook(XLSX, data_only=True)[THEMES_SHEET]
    rows = [tuple(r) for r in ws.iter_rows(values_only=True)]
    header = rows[2]
    q_cols = {c: text(v) for c, v in enumerate(header) if text(v) and c < min(HEURISTIC_COLS) and c > MAIN_SOURCE_COL}
    h_cols = {c: text(header[c]) for c in HEURISTIC_COLS if c < len(header) and text(header[c])}
    out, theme, main = [], "", ""
    for i, r in enumerate(rows[4:], start=5):
        if not any(text(v) for v in r):
            continue
        if text(r[THEME_COL]):
            theme = text(r[THEME_COL])
        if text(r[MAIN_FACTOR_COL]):
            main = text(r[MAIN_FACTOR_COL])
        for c, name in q_cols.items():
            if text(r[c - 1]) or text(r[c]):
                factor = text(r[c]) if text(r[c - 1]) else ""  # name cell empty: factor not given
                out.append({"theme": theme, "main_factor": main, "source_type": "questionnaire",
                            "source": name, "element": factor, "sheet_row": i})
        for c, name in h_cols.items():
            if c < len(r) and text(r[c]):
                out.append({"theme": theme, "main_factor": main, "source_type": "vis-heuristics",
                            "source": name, "element": text(r[c]), "sheet_row": i})
        if text(r[MAIN_SOURCE_COL]) and not text(r[MAIN_FACTOR_COL]):
            # themes without a questionnaire factor name their source in column C (e.g. WALL 2019)
            out.append({"theme": theme, "main_factor": "", "source_type": "note",
                        "source": text(r[MAIN_SOURCE_COL]), "element": "", "sheet_row": i})
    return pd.DataFrame(out)


# Sheet "Themes - Scales analysis": header row 3 holds one column per questionnaire (columns H-Y) and per
# heuristic set (AA-AF); column C = observation, D = working definition, E = theme, F = main factor,
# G = questionnaire of the main factor, e.g. "(USE)" (for the themes from the heuristics, a note).
OBS_COL, DEF_COL, MAP_THEME_COL, MAP_MAIN_COL, MAP_MAIN_SRC_COL = 2, 3, 4, 5, 6
MAP_Q_COLS = range(7, 25)
MAP_H_COLS = range(26, 32)


def mapping() -> pd.DataFrame:
    import openpyxl
    ws = openpyxl.load_workbook(XLSX, data_only=True)[MAPPING_SHEET]
    rows = [tuple(r) for r in ws.iter_rows(values_only=True)]
    header = rows[2]
    out, theme, main, main_src = [], "", "", ""
    for i, r in enumerate(rows[4:], start=5):
        if not any(text(v) for v in r):
            continue
        if text(r[MAP_THEME_COL]) == "Themes":
            continue
        if text(r[MAP_THEME_COL]):
            theme, main, main_src = text(r[MAP_THEME_COL]), "", ""
        if text(r[MAP_MAIN_COL]) or text(r[MAP_MAIN_SRC_COL]):
            main, main_src = text(r[MAP_MAIN_COL]), text(r[MAP_MAIN_SRC_COL])
        flags = {"has_observation": bool(text(r[OBS_COL])), "has_definition": bool(text(r[DEF_COL]))}
        for cols, kind in ((MAP_Q_COLS, "questionnaire"), (MAP_H_COLS, "vis-heuristics")):
            for c in cols:
                if c < len(r) and text(r[c]):
                    out.append({"sheet_row": i, "theme": theme, "main_factor": main, "main_factor_source": main_src,
                                "source_type": kind, "source": text(header[c]), "element": text(r[c]), **flags})
    return pd.DataFrame(out)


def main() -> None:
    restricted_data.require(PHASE_DIR, f"team-sheets/{SHEET_FILE}")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    r = ratings()
    r.to_csv(RAW_DIR / "existing-scales-ratings.csv", index=False)
    t = themes()
    t.to_csv(RAW_DIR / "existing-scales-themes.csv", index=False)
    print(f"existing-scales-ratings.csv: {len(r)} (questionnaire, factor) rows")
    print(f"existing-scales-themes.csv: {len(t)} rows, {t['theme'].nunique()} themes")
    m = mapping()
    m.to_csv(RAW_DIR / "existing-scales-theme-mapping.csv", index=False)
    print(f"existing-scales-theme-mapping.csv: {len(m)} rows, {m['theme'].nunique()} themes, "
          f"{m[['theme', 'main_factor']].drop_duplicates().shape[0]} (theme, main factor) pairs")


if __name__ == "__main__":
    main()
