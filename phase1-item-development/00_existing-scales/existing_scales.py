"""Step 00: assessment of existing UX questionnaires (factor relevance, themes, coverage of the final items).

Before writing any item, the team asked whether a new scale was needed (May 2024). It compiled
existing UX questionnaires, five researchers judged the relevance of each factor for visual
analytics, the team agreed a consensus, grouped the retained factors into themes and completed the
themes with visualization heuristics. The 13 themes became the coding frame of the literature review
(step 01); the items of the questionnaires were reviewed again later against the P0+P1 concepts
(source P2 of the item pool, step 04).

Reads phase1-item-development/data/raw/ (built by data/prepare_existing_scales.py and
data/prepare_item_sources.py) and writes, to output/:
    questionnaires.csv            the 21 questionnaires: source of the selection, factors, decisions,
                                  items reviewed in P2 and their classification
    factors.csv                   one row per factor (104): the five judgements (normalised), whether
                                  they were split, the consensus, the final decision and its basis
    factor-decisions-summary.csv  counts of factors by status and decision
    themes.csv                    the 13 themes: questionnaire factors and visualization heuristics
                                  grouped in each
    theme-factor-mapping.csv      the mapping study behind the themes: for each theme and main factor, the
                                  corresponding factors of the questionnaires and elements of the heuristics
    factors-mapped-to-themes.csv  the judged factors (104 minus the item rows), their decision and whether they
                                  appear in the mapping study
    final-items-equivalents.csv   for each item of the validated scale, the P2 items (INCLUDE or MAYBE)
                                  that the team mapped to the same P0+P1 concept, by questionnaire
    p2-coverage-summary.csv       P2 items by classification and by mapping (existing concept, new
                                  concept, other)
    table-existing-scales.tex     LaTeX table (appendix): questionnaires, source, factor decisions, P2 items
    table-existing-scales-themes.tex  LaTeX table: themes and the questionnaires / heuristics behind them
    table-theme-factor-mapping.tex    LaTeX table* (appendix): the mapping of factors and heuristics to themes
    table-final-items-equivalents.tex LaTeX table* (appendix): equivalents of the final items in other questionnaires
    summary.txt                   the numbers quoted in the paper

Decisions applied here (recorded in the phase context; not in the spreadsheet):
    - IMI "Perceived competence" has no consensus in the sheet; decided INCLUDE (Eliane, 2026-12-06),
      as the other IMI factors and as its five items at item level.
    - PREVis, BeauVis and VisEngage were assessed only at item level (no factor judgements).
    - SUMI "Global" and SUPR-Q "Overall Quality" are global scores, left out of the factor assessment.
    - Rows without a factor name and without a consensus are item rows, not factors (the trust scale of
      Jian et al., unidimensional, has a consensus without a factor name: one factor); the second "Presence" entry repeats the
      Presence Questionnaire (PQ and ITQ, Witmer & Singer 1998) and counts as the same questionnaire;
      the row whose scale cell holds an instruction text ("With the help of the word pairs ...", factor
      "Ergonomic quality") is an AttrakDiff row.
    - Only the consensus is reported, not inter-rater agreement (Eliane, 2026-12-06): the researchers
      did not use the same answer categories.

--check compares the counts with the values recorded in the phase context on 2026-12-06.

Run from the repository root:
    python phase1-item-development/00_existing-scales/existing_scales.py [--check]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

STEP_DIR = Path(__file__).resolve().parent
PHASE_DIR = STEP_DIR.parent
RAW = PHASE_DIR / "data" / "raw"
OUT_DIR = STEP_DIR / "output"

RATERS = ["A", "F", "EL", "EM", "P"]  # Anne-Flore, Florent, Eliane, Emanuele, Petra
FINAL_ITEMS = ["P0-22-A", "P0-26", "P0-27", "P0-60", "P0-64", "P0-67", "P0-88", "P0-89", "P0-97",
               "P0-98", "P1-06", "P3-01", "P40-26-A"]
DERIVED = {"P40-26-A": "P0-26"}  # added in the cognitive interviews, derived from P0-26

PERRIG_DARIN, PERRIG, DARIN, MECUE, VIS = (
    "Perrig et al. 2024 and Darin et al. 2019", "Perrig et al. 2024", "Darin et al. 2019",
    "Prior work; van Willigen 2019", "Visualization research")

# Name in the team sheet -> (name in the paper, source of the selection, order in the tables).
# Perrig et al. 2024: the "top ten" scales of CHI 2019-2022 (13 because of ties).
# Darin et al. 2019: catalog of 116 UX evaluation instruments (checked entry by entry on 2026-12-06).
QUESTIONNAIRES = {
    "SUS": ("SUS", PERRIG, 1),
    "UEQ": ("UEQ", PERRIG_DARIN, 2),
    "NASA-TLX": ("NASA-TLX", PERRIG, 3),
    "USE": ("USE", PERRIG_DARIN, 4),
    "Power User Scale": ("Power User Scale", PERRIG, 5),
    "AttrakDiff": ("AttrakDiff", PERRIG_DARIN, 6),
    "Intrinsic Motivation": ("IMI (Intrinsic Motivation Inventory)", PERRIG_DARIN, 7),
    "IPQ (igroup presence questionnaire)": ("IPQ (igroup Presence Questionnaire)", PERRIG_DARIN, 8),
    "Trust betwee People and Automation Scale": ("Trust between People and Automation", PERRIG_DARIN, 9),
    "Trust between People and Automation Scale": ("Trust between People and Automation", PERRIG_DARIN, 9),
    "Presence": ("Presence and Immersive Tendency (PQ/ITQ)", PERRIG_DARIN, 10),
    "Presence (include Presence and Immersive tendency questionnaires below)":
        ("Presence and Immersive Tendency (PQ/ITQ)", PERRIG_DARIN, 10),
    "PXI Player Experience Inventory (Funcional and Psychosocial Consequences)":
        ("PXI (Player Experience Inventory)", PERRIG, 11),
    "Emotions - SAM non-verbal pictorial X Semantic Differential scale)": ("SAM (Self-Assessment Manikin)", PERRIG_DARIN, 12),
    "Recommender Systems": ("Recommender systems (user-centric evaluation)", PERRIG, 13),
    "QUIS": ("QUIS", DARIN, 14),
    "SUMI": ("SUMI", DARIN, 15),
    "PSSUQ": ("PSSUQ", DARIN, 16),
    "SUPR-Q": ("SUPR-Q", DARIN, 17),
    "meCUE": ("meCUE", MECUE, 18),
    "PREVis": ("PREVis", VIS, 19),
    "BEAUVis": ("BeauVis", VIS, 20),
    "VisEngage": ("VisEngage", VIS, 21),
}
# Short names for the LaTeX tables (the full names are in the CSV outputs and the table captions).
SHORT = {"IMI (Intrinsic Motivation Inventory)": "IMI", "IPQ (igroup Presence Questionnaire)": "IPQ",
         "Trust between People and Automation": "Trust (Jian et al.)",
         "Presence and Immersive Tendency (PQ/ITQ)": "PQ/ITQ", "PXI (Player Experience Inventory)": "PXI",
         "SAM (Self-Assessment Manikin)": "SAM", "Recommender systems (user-centric evaluation)": "Recommender"}


def short(name: str) -> str:
    return SHORT.get(name, name)


INSTRUCTION_ROW = "With the help of the word pairs"  # AttrakDiff instruction text in the scale cell
REPEATED_PRESENCE = "Presence (include Presence and Immersive tendency questionnaires below)"
GLOBAL_SCORES = {("SUMI", "Global"), ("SUPR-Q", "Overall Quality")}
TEAM_DECISIONS = {("Intrinsic Motivation", "Perceived competence"): ("INCLUDE", "team decision 2026-12-06")}

# Short names of the visualization heuristics and guidelines of the theme sheet (columns AO-AT).
HEURISTICS = {
    "Scholtz + Adagha": "Scholtz; Adagha et al.",
    "Wall - Value driven heuristic": "Wall et al.",
    "Scapin et al.": "Scapin and Bastien",
    "Freitas et al.": "Freitas et al.",
    "Shneiderman": "Shneiderman",
    "Other Vis Heuristic Papers": "other heuristics",
}
# Short names of the heuristic sets in the mapping table.
HEURISTICS_SHORT = {"Scholtz + Adagha": "Scholtz/Adagha", "Wall - Value driven heuristic": "Wall",
                    "Scapin et al.": "Scapin", "Freitas et al.": "Freitas", "Shneiderman": "Shneiderman",
                    "Other Vis Heuristic Papers": "other"}
# Display fixes for the mapping table (typos and separators of the team sheet; the raw CSV keeps the sheet text).
ELEMENT_FIXES = {"Capacilities": "Capabilities", "perfomance": "performance", "+++": " + ", "++": " + "}
# Mapping elements whose name differs from the judged factor (sheet "All Scales Topics Relevance"): a factor split
# into two elements, two factors combined in one element, or a different spelling. Other elements have the same name
# as the judged factor of their questionnaire. Checked 2026-12-07.
ELEMENT_TO_FACTORS = {
    ("NASA-TLX", "Temporal Demand - Pressure"): ["Temporal demand"],
    ("NASA-TLX", "Temporal Demand - Pace"): ["Temporal demand"],
    ("NASA-TLX", "Performance + Effort"): ["Performance", "Effort"],
    ("IMI", "Tension - Pressure"): ["Tension-pressure"],
    ("PQ/ITQ", "Interface quality - control"): ["Involvement/Control"],
    ("PSSUQ", "System and Interface Quality"): ["System Quality", "Interface Quality"],
    ("QUIS", "System Capabilities - Learning"): ["Learning"],
    ("QUIS", "Screen + Terminology and system information"): ["Screen", "Terminology and system information"],
    ("meCUE", "Positive and Negative Emotions"): ["Positive Emotions (PA, PD)", "Negative Emotions (NA, ND)"],
    ("meCUE", "Visual aesthetics"): ["Visual aesthetics (A)"],
    ("Trust (Jian et al.)", "Trust"): ["(single factor)"],
}
MAIN_SOURCE_LABEL = {"USE": "USE", "SUMI": "SUMI", "Presence": "PQ/ITQ", "UEQ": "UEQ", "NASA-TLX": "NASA-TLX",
                     "QUIS": "QUIS", "TRUST": "Jian et al.", "PSSUQ": "PSSUQ", "meCUE": "meCUE"}
THEME_ORDER = ["Ease of Use", "Ease of Learning", "Satisfaction", "Understandability", "Effectiveness",
               "Efficiency", "Trust in the system", "Trust in the data", "Visual Quality", "Flexibility",
               "Insights", "Collaboration", "Visualization tasks"]

# Expected values (phase context, 2026-12-06).
EXPECTED = {"mapping_pairs": 25, "mapping_entries": 73, "mapped_factors": 65, "mapped_INCLUDE": 53,
            "mapped_MAYBE": 9, "mapped_EXCLUDE": 3, "questionnaires": 21, "factors": 104, "decided": 86, "INCLUDE": 54, "MAYBE": 17, "EXCLUDE": 15,
            "item_level_only": 16, "global": 2, "perrig": 13, "darin": 12, "themes": 13,
            "p2_items": 472, "p2_relevant": 420, "p2_existing_concept": 238, "p2_new_concept": 78}


def label(name: str) -> str:
    if str(name).startswith(INSTRUCTION_ROW):
        return QUESTIONNAIRES["AttrakDiff"][0]
    return QUESTIONNAIRES[str(name).strip()][0]


def source_of(lab: str) -> tuple[str, int]:
    for name, (l, s, o) in QUESTIONNAIRES.items():
        if l == lab:
            return s, o
    raise KeyError(lab)


def vote(v) -> str:
    """Normalise a judgement: R relevant (with or without adaptations, essential), P partially, N not."""
    v = "" if pd.isna(v) else str(v).strip().lower()
    if v.startswith("not"):
        return "N"
    if v.startswith("partially"):
        return "P"
    if v.startswith("relevant") or v.startswith("essential"):
        return "R"
    return ""  # empty, "See comments", "Similar to other", formula errors


# --------------------------------------------------------------------------- factors

def factors() -> pd.DataFrame:
    r = pd.read_csv(RAW / "existing-scales-ratings.csv", dtype=str, keep_default_na=False)
    rows = []
    for _, x in r.iterrows():
        q, f = x["questionnaire"], x["factor"]
        if q.startswith(INSTRUCTION_ROW):
            status = "not a factor: AttrakDiff row with the instruction text in the scale cell"
        elif not f and not x["consensus"]:
            status = "not a factor: item rows without a factor name"
        elif q == REPEATED_PRESENCE:
            status = "not a factor: repeated entry of the Presence Questionnaire"
        else:
            status = "factor"
        votes = [vote(x[f"rating_{k}"]) for k in RATERS]
        given = [v for v in votes if v]
        if not f and status == "factor":
            f = "(single factor)"  # unidimensional questionnaire judged as a whole (Jian et al.)
        row = {"questionnaire": label(q), "sheet_questionnaire": q, "factor": f, "item_rows": int(x["item_rows"]),
               **{f"vote_{k}": v for k, v in zip(RATERS, votes)},
               "votes_given": len(given), "split": len(set(given)) > 1,
               "consensus": x["consensus"].upper(), "discussion": x["discussion"], "status": status}
        if status == "factor":
            if (q, f) in GLOBAL_SCORES:
                row.update(decision="", basis="global score, not assessed")
            elif source_of(row["questionnaire"])[0] == VIS:
                row.update(decision="", basis="assessed at item level only")
            elif row["consensus"]:
                row.update(decision=row["consensus"], basis="consensus in the sheet")
            elif (q, f) in TEAM_DECISIONS:
                d, b = TEAM_DECISIONS[(q, f)]
                row.update(decision=d, basis=b)
            else:
                row.update(decision="", basis="UNRESOLVED")
        else:
            row.update(decision="", basis="")
        rows.append(row)
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- P2 coverage

def p2_items() -> pd.DataFrame:
    p2 = pd.read_csv(RAW / "source-p2-scales.csv", dtype=str, keep_default_na=False)
    p2["questionnaire"] = p2["scale"].map(label)
    p2["mapping"] = "other"
    p2.loc[p2["new_concept"].str.strip() != "", "mapping"] = "new concept"
    p2.loc[(p2["new_concept"].str.strip() == "") & (p2["concept_p0_p1"].str.strip() != ""), "mapping"] = "existing concept"
    return p2


def final_items_equivalents(p2: pd.DataFrame) -> pd.DataFrame:
    pool = pd.read_csv(RAW / "item-pool.csv", dtype=str, keep_default_na=False)
    rel = p2[p2["classification"].isin(["INCLUDE", "MAYBE"]) & (p2["mapping"] == "existing concept")].copy()
    rel["key"] = rel["concept_p0_p1"].str.strip().str.lower()
    rel["topic_key"] = rel["topic_p0_p1"].str.strip().str.lower()
    rows = []
    for item in FINAL_ITEMS:
        base = DERIVED.get(item, item)
        p = pool[pool["item"] == base].iloc[0]
        if p["concept"] == "__":  # topic-level item: match the topic
            key, m = p["topic"], rel[rel["topic_key"] == p["topic"].lower()]
        else:
            key = f"{p['topic']}-{p['concept']}"
            m = rel[rel["key"] == key.lower()]
        by_q = m["questionnaire"].value_counts()
        rows.append({"item": item, "derived_from": DERIVED.get(item, ""), "topic": p["topic"],
                     "concept": "" if p["concept"] == "__" else p["concept"], "matched_on": key,
                     "equivalent_items": len(m), "questionnaires": len(by_q),
                     "by_questionnaire": "; ".join(f"{q} {n}" for q, n in by_q.items()),
                     "by_questionnaire_short": ", ".join(f"{short(q)} {n}" for q, n in by_q.items())})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- themes

def themes() -> pd.DataFrame:
    t = pd.read_csv(RAW / "existing-scales-themes.csv", dtype=str, keep_default_na=False)
    t = t[t["theme"].isin(THEME_ORDER)].copy()
    rows = []
    for th in THEME_ORDER:
        x = t[t["theme"] == th]
        qs = x[x["source_type"] == "questionnaire"]
        qlabels = sorted({label(s) for s in qs["source"]}, key=lambda l: source_of(l)[1])
        hs = x[x["source_type"] == "vis-heuristics"]
        hlabels = [HEURISTICS.get(h, h) for h in dict.fromkeys(hs["source"])]
        notes = x[x["source_type"] == "note"]["source"].tolist()
        rows.append({"theme": th.strip(), "questionnaire_factors": len(qs), "questionnaires": len(qlabels),
                     "questionnaire_list": "; ".join(qlabels), "heuristic_elements": len(hs),
                     "heuristics_list": "; ".join(hlabels), "note": "; ".join(notes)})
    return pd.DataFrame(rows)


def clean(text: str) -> str:
    for a, b in ELEMENT_FIXES.items():
        text = text.replace(a, b)
    return " ".join(text.split()).strip(" :,-")


def theme_mapping() -> pd.DataFrame:
    m = pd.read_csv(RAW / "existing-scales-theme-mapping.csv", dtype=str, keep_default_na=False)
    m = m[m["theme"].str.strip().isin(THEME_ORDER)].copy()
    m["theme"] = m["theme"].str.strip()
    vis_theme = m["main_factor"].str.strip() == ""
    src = m["main_factor_source"].str.strip("() ")
    m["main_factor_display"] = m["main_factor"].map(clean)
    m["main_factor_from"] = src.map(lambda x: MAIN_SOURCE_LABEL.get(x, ""))
    m.loc[vis_theme, "main_factor_display"] = ""
    m.loc[vis_theme, "main_factor_from"] = "visualization heuristics"
    is_q = m["source_type"] == "questionnaire"
    m["source_display"] = m["source"]
    m.loc[is_q, "source_display"] = m.loc[is_q, "source"].map(lambda x: short(label(x)))
    m.loc[~is_q, "source_display"] = m.loc[~is_q, "source"].map(lambda x: HEURISTICS_SHORT.get(x, x))
    m["element_display"] = m["element"].map(clean)
    m["theme_order"] = m["theme"].map(THEME_ORDER.index)
    m["sheet_row"] = m["sheet_row"].astype(int)
    m = m.sort_values(["theme_order", "sheet_row"], kind="stable")
    return m[["theme", "main_factor_display", "main_factor_from", "source_type", "source_display",
              "element_display", "has_definition", "has_observation", "sheet_row"]].rename(
        columns={"main_factor_display": "main_factor", "source_display": "source", "element_display": "element"})


def link_mapping_to_factors(tm: pd.DataFrame, fx: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Add to each questionnaire element of the mapping the judged factor(s) and their decision; return the
    mapping and the judged factors with a column saying whether they were mapped."""
    f = fx[fx["status"] == "factor"].copy()
    f["short"] = f["questionnaire"].map(short)
    f["name"] = f["factor"].str.strip(" ,")
    tm = tm.copy()
    tm["judged_factors"], tm["decisions"] = "", ""
    used = set()
    for i, r in tm[tm["source_type"] == "questionnaire"].iterrows():
        names = ELEMENT_TO_FACTORS.get((r["source"], r["element"]), [r["element"]])
        rows = [f[(f["short"] == r["source"]) & (f["name"] == n)] for n in names]
        bad = [n for n, x in zip(names, rows) if len(x) != 1]
        if bad:
            raise SystemExit(f"Mapping element without a judged factor: {r['source']}: {r['element']} -> {bad}")
        used.update(x.index[0] for x in rows)
        tm.at[i, "judged_factors"] = "; ".join(names)
        tm.at[i, "decisions"] = "; ".join(x["decision"].iloc[0] for x in rows)
    f["mapped"] = f.index.isin(used)
    return tm, f


def latex_mapping(m: pd.DataFrame) -> str:
    lines = [r"% Generated by phase1-item-development/00_existing-scales/existing_scales.py -- do not edit by hand",
             r"\begin{table*}[tbp]", r"\centering",
             r"\caption{Mapping study behind the themes of Table~\ref{tab:existing-scales-themes}. For each theme, "
             r"the team chose main factors (with the questionnaire they come from) and mapped to them the factors "
             r"of other questionnaires, which often name similar constructs differently, and the elements of "
             r"visualization heuristics and guidelines (Scholtz/Adagha~\cite{Scholtz2006,Adagha2017}, "
             r"Wall~\cite{wall_heuristic_2019}, Scapin~\cite{Scapin1997}, Freitas~\cite{freitas2002evaluating}, "
             r"Shneiderman~\cite{SHNEIDERMAN2003}). The last three themes come only from the heuristics. "
             r"Questionnaire abbreviations as in Table~\ref{tab:existing-scales}.}",
             r"\label{tab:theme-factor-mapping}", r"\scriptsize",
             # needs \usepackage{array} in the paper (ragged-right p columns)
             r"\begin{tabular}{>{\raggedright\arraybackslash}p{0.12\textwidth}>{\raggedright\arraybackslash}p{0.16\textwidth}"
             r">{\raggedright\arraybackslash}p{0.39\textwidth}>{\raggedright\arraybackslash}p{0.21\textwidth}}", r"\toprule",
             r"Theme & Main factor & Corresponding factors in questionnaires & Visualization heuristics \\", r"\midrule"]
    prev_theme = None
    for (th, mf, frm), g in m.groupby(["theme", "main_factor", "main_factor_from"], sort=False):
        q = g[g["source_type"] == "questionnaire"]
        h = g[g["source_type"] == "vis-heuristics"]
        qs = "; ".join(f"{a}: {b}" for a, b in dict.fromkeys(zip(q["source"], q["element"])))
        hs = "; ".join(f"{a}: {b}" for a, b in dict.fromkeys(zip(h["source"], h["element"])))
        main = f"{mf} ({frm})" if mf and frm and f"({frm})" not in mf else (mf or "--")
        if th != prev_theme and prev_theme is not None:
            lines.append(r"\midrule")
        lines.append(f"{tex_escape(th) if th != prev_theme else ''} & {tex_escape(main)} & "
                     f"{tex_escape(qs) or '--'} & {tex_escape(hs) or '--'} \\\\")
        prev_theme = th
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------- outputs

def questionnaires_table(fx: pd.DataFrame, p2: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for lab in dict.fromkeys(l for l, _, _ in QUESTIONNAIRES.values()):
        src, order = source_of(lab)
        f = fx[(fx["questionnaire"] == lab) & (fx["status"] == "factor")]
        d = f["decision"].value_counts()
        it = p2[p2["questionnaire"] == lab]["classification"].value_counts()
        rows.append({"order": order, "questionnaire": lab, "source": src, "factors": len(f),
                     "INCLUDE": int(d.get("INCLUDE", 0)), "MAYBE": int(d.get("MAYBE", 0)),
                     "EXCLUDE": int(d.get("EXCLUDE", 0)),
                     "not_assessed": int((f["decision"] == "").sum()),
                     "p2_items": int(it.sum()), "p2_include": int(it.get("INCLUDE", 0)),
                     "p2_maybe": int(it.get("MAYBE", 0)), "p2_exclude": int(it.get("EXCLUDE", 0))})
    return pd.DataFrame(rows).sort_values("order").drop(columns="order")


def tex_escape(s: str) -> str:
    return str(s).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


def latex_questionnaires(q: pd.DataFrame) -> str:
    src_short = {PERRIG_DARIN: "P, D", PERRIG: "P", DARIN: "D", MECUE: "W", VIS: "V"}
    lines = [r"% Generated by phase1-item-development/00_existing-scales/existing_scales.py -- do not edit by hand",
             r"\begin{table}[tbp]", r"\centering",
             r"\caption{Existing questionnaires assessed before item generation. Source: P = most used scales in "
             r"CHI 2019--2022~\cite{perrig_2024}; D = catalog of UX evaluation instruments~\cite{darin2019instrument}; "
             r"W = examined for data visualization~\cite{willigen2019} and used in our prior work; "
             r"V = visualization research. IMI: Intrinsic Motivation Inventory; IPQ: igroup Presence Questionnaire; "
             r"PQ/ITQ: Presence and Immersive Tendency Questionnaires; PXI: Player Experience Inventory; "
             r"SAM: Self-Assessment Manikin; Recommender: user-centric evaluation of recommender systems. Factors: relevance for visual analytics agreed by five researchers "
             r"(--: global score or questionnaire assessed at item level only). Items: later review of the items "
             r"against the concepts of the pool (source P2).}",
             r"\label{tab:existing-scales}", r"\footnotesize", r"\resizebox{\columnwidth}{!}{%",
             r"\begin{tabular}{llrrrrrrrr}", r"\toprule",
             r" & & \multicolumn{4}{c}{Factors} & \multicolumn{4}{c}{Items (P2)} \\",
             r"\cmidrule(lr){3-6}\cmidrule(lr){7-10}",
             r"Questionnaire & Source & Total & Incl. & Maybe & Excl. & Total & Incl. & Maybe & Excl. \\", r"\midrule"]
    for _, r in q.iterrows():
        f = [r["factors"], r["INCLUDE"], r["MAYBE"], r["EXCLUDE"]]
        fs = " & ".join(str(v) for v in f) if r["not_assessed"] < r["factors"] else f"{r['factors']} & -- & -- & --"
        if 0 < r["not_assessed"] < r["factors"]:
            fs = f"{r['factors']}\\textsuperscript{{a}} & {r['INCLUDE']} & {r['MAYBE']} & {r['EXCLUDE']}"
        lines.append(f"{tex_escape(short(r['questionnaire']))} & {src_short[r['source']]} & {fs} & {r['p2_items']} & "
                     f"{r['p2_include']} & {r['p2_maybe']} & {r['p2_exclude']} \\\\")
    t = q[["factors", "INCLUDE", "MAYBE", "EXCLUDE", "p2_items", "p2_include", "p2_maybe", "p2_exclude"]].sum()
    lines += [r"\midrule",
              f"Total ({len(q)} questionnaires) & & {t['factors']} & {t['INCLUDE']} & {t['MAYBE']} & {t['EXCLUDE']} & "
              f"{t['p2_items']} & {t['p2_include']} & {t['p2_maybe']} & {t['p2_exclude']} \\\\",
              r"\bottomrule", r"\end{tabular}}",
              r"\par\smallskip{\scriptsize \textsuperscript{a}\,Includes one global score that was not assessed.}",
              r"\end{table}", ""]
    return "\n".join(lines)


def latex_themes(th: pd.DataFrame) -> str:
    lines = [r"% Generated by phase1-item-development/00_existing-scales/existing_scales.py -- do not edit by hand",
             r"\begin{table*}[tbp]", r"\centering",
             r"\caption{Themes of the assessment of existing questionnaires. The first ten themes group factors of "
             r"the questionnaires; visualization heuristics and guidelines were mapped onto them and added the last "
             r"three themes, which have no counterpart in the questionnaires (mapping in "
             r"Table~\ref{tab:theme-factor-mapping}). Mappings: questionnaire factors mapped to the theme; a factor can be "
             r"mapped to more than one theme, so the 73 mappings involve 65 distinct factors. These themes were the coding frame of the literature review "
             r"(Section~\ref{sec:sistematic_rev}). Abbreviations as in Table~\ref{tab:existing-scales}.}",
             r"\label{tab:existing-scales-themes}", r"\footnotesize",
             r"\begin{tabular}{lrp{0.5\textwidth}p{0.22\textwidth}}", r"\toprule",
             r"Theme & Mappings & Questionnaires & Visualization heuristics \\", r"\midrule"]
    for _, r in th.iterrows():
        lines.append(f"{tex_escape(r['theme'])} & {r['questionnaire_factors']} & "
                     f"{tex_escape('; '.join(short(x) for x in r['questionnaire_list'].split('; ') if x)) or '--'} & {tex_escape(r['heuristics_list']) or '--'} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    return "\n".join(lines)


def latex_equivalents(eq: pd.DataFrame) -> str:
    lines = [r"% Generated by phase1-item-development/00_existing-scales/existing_scales.py -- do not edit by hand",
             r"\begin{table*}[tbp]", r"\centering",
             r"\caption{Items of the validated scale and the items of other questionnaires (source P2, classified "
             r"Include or Maybe) that the team mapped to the same concept of the pool. These items were not added "
             r"to the pool because the concept was already covered. Matching is by concept, not item by item. "
             r"Abbreviations as in Table~\ref{tab:existing-scales}.}",
             r"\label{tab:final-items-equivalents}", r"\footnotesize",
             r"\begin{tabular}{llrp{0.38\textwidth}}", r"\toprule",
             r"Item & Topic -- concept & Items & Questionnaires \\", r"\midrule"]
    for _, r in eq.iterrows():
        tc = r["topic"] + (f" -- {r['concept']}" if r["concept"] else "")
        it = r["item"] + (f" (from {r['derived_from']})" if r["derived_from"] else "")
        lines.append(f"{it} & {tex_escape(tc)} & {r['equivalent_items']} & {tex_escape(r['by_questionnaire_short'])} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}", ""]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="compare the counts with the phase context")
    args = ap.parse_args()
    OUT_DIR.mkdir(exist_ok=True)

    fx = factors()
    unresolved = fx[fx["basis"] == "UNRESOLVED"]
    if len(unresolved):
        raise SystemExit(f"Factors without decision: {unresolved[['questionnaire', 'factor']].values.tolist()}")
    fx.to_csv(OUT_DIR / "factors.csv", index=False)
    real = fx[fx["status"] == "factor"]
    decided = real[real["decision"] != ""]
    summ = (fx.assign(decision=fx["decision"].replace("", "-"), basis=fx["basis"].replace("", "-"))
              .groupby(["status", "basis", "decision"]).size().rename("factors").reset_index())
    summ.to_csv(OUT_DIR / "factor-decisions-summary.csv", index=False)

    p2 = p2_items()
    q = questionnaires_table(fx, p2)
    q.to_csv(OUT_DIR / "questionnaires.csv", index=False)
    th = themes()
    th.to_csv(OUT_DIR / "themes.csv", index=False)
    tm, judged = link_mapping_to_factors(theme_mapping(), fx)
    tm.to_csv(OUT_DIR / "theme-factor-mapping.csv", index=False)
    judged[["questionnaire", "factor", "decision", "basis", "mapped"]].to_csv(
        OUT_DIR / "factors-mapped-to-themes.csv", index=False)
    mapped = judged[judged["mapped"]]
    (OUT_DIR / "table-theme-factor-mapping.tex").write_text(latex_mapping(tm), encoding="utf-8")
    eq = final_items_equivalents(p2)
    eq.to_csv(OUT_DIR / "final-items-equivalents.csv", index=False)
    cov = (p2.groupby(["classification", "mapping"]).size().rename("items").reset_index())
    cov.to_csv(OUT_DIR / "p2-coverage-summary.csv", index=False)

    (OUT_DIR / "table-existing-scales.tex").write_text(latex_questionnaires(q), encoding="utf-8")
    (OUT_DIR / "table-existing-scales-themes.tex").write_text(latex_themes(th), encoding="utf-8")
    (OUT_DIR / "table-final-items-equivalents.tex").write_text(latex_equivalents(eq), encoding="utf-8")

    rel = p2[p2["classification"].isin(["INCLUDE", "MAYBE"])]
    pairs = tm[["theme", "main_factor"]].drop_duplicates()
    n = {
        "mapping_pairs": len(pairs),
        "mapping_entries": int((tm["source_type"] == "questionnaire").sum()),
        "mapped_factors": len(mapped),
        **{f"mapped_{k}": int((mapped["decision"] == k).sum()) for k in ["INCLUDE", "MAYBE", "EXCLUDE"]},
        "questionnaires": len(q),
        "perrig": int(q["source"].isin([PERRIG, PERRIG_DARIN]).sum()),
        "darin": int(q["source"].isin([DARIN, PERRIG_DARIN]).sum()),
        "factors": len(real), "decided": len(decided),
        **{k: int((decided["decision"] == k).sum()) for k in ["INCLUDE", "MAYBE", "EXCLUDE"]},
        "item_level_only": int((real["basis"] == "assessed at item level only").sum()),
        "global": int((real["basis"] == "global score, not assessed").sum()),
        "themes": len(th),
        "p2_items": len(p2), "p2_relevant": len(rel),
        "p2_existing_concept": int((rel["mapping"] == "existing concept").sum()),
        "p2_new_concept": int((rel["mapping"] == "new concept").sum()),
    }
    split = decided[decided["votes_given"] > 0]
    lines = [
        "Assessment of existing UX questionnaires (step 00)",
        f"Questionnaires: {n['questionnaires']} (Perrig et al. 2024: {n['perrig']}; in the catalog of Darin et al. 2019: "
        f"{n['darin']}; of these, only in Darin: {int((q['source'] == DARIN).sum())}; meCUE: 1; visualization: "
        f"{int((q['source'] == VIS).sum())})",
        f"Questionnaires assessed at factor level: {int((q['factors'] > q['not_assessed']).sum())}",
        f"Factors: {n['factors']}; with a decision: {n['decided']} (INCLUDE {n['INCLUDE']}, MAYBE {n['MAYBE']}, "
        f"EXCLUDE {n['EXCLUDE']}); assessed at item level only: {n['item_level_only']}; global scores: {n['global']}",
        f"Decided by the team on 2026-12-06 (no consensus in the sheet): "
        f"{(decided['basis'] == 'team decision 2026-12-06').sum()}",
        f"Factors with split judgements: {int(split['split'].sum())} of {len(split)}; MAYBE factors with split "
        f"judgements: {int(split[split['decision'] == 'MAYBE']['split'].sum())} of {n['MAYBE']}",
        f"Themes: {n['themes']} ({', '.join(th['theme'])}); without questionnaire factors: "
        f"{', '.join(th[th['questionnaire_factors'] == 0]['theme'])}",
        f"Mapping study: {len(pairs)} (theme, main factor) pairs in {tm['theme'].nunique()} themes; "
        f"{int((tm['source_type'] == 'questionnaire').sum())} questionnaire factors of "
        f"{tm.loc[tm['source_type'] == 'questionnaire', 'source'].nunique()} questionnaires and "
        f"{int((tm['source_type'] == 'vis-heuristics').sum())} heuristic elements mapped",
        f"Mapping entries vs judged factors: {n['mapping_entries']} entries (a factor can be mapped to more than "
        f"one theme, split, or combined with another) = {n['mapped_factors']} distinct judged factors: INCLUDE "
        f"{n['mapped_INCLUDE']}, MAYBE {n['mapped_MAYBE']}, EXCLUDE {n['mapped_EXCLUDE']} "
        f"({'; '.join(mapped[mapped['decision'] == 'EXCLUDE'].apply(lambda r: short(r['questionnaire']) + ': ' + r['factor'], axis=1))})",
        f"Judged INCLUDE/MAYBE factors not mapped: "
        f"{'; '.join(judged[~judged['mapped'] & judged['decision'].isin(['INCLUDE', 'MAYBE'])].apply(lambda r: short(r['questionnaire']) + ': ' + r['factor'].strip(' ,') + ' (' + r['decision'] + ')', axis=1))}",
        f"P2 items (Items Historic): {n['p2_items']}; INCLUDE or MAYBE: {n['p2_relevant']}; of these mapped to an "
        f"existing P0+P1 concept: {n['p2_existing_concept']}, suggesting a new concept: {n['p2_new_concept']}",
        "Final items with equivalents in other questionnaires (by concept): "
        f"{int((eq['equivalent_items'] > 0).sum())} of {len(eq)}",
    ]
    (OUT_DIR / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

    if args.check:
        bad = {k: (n[k], v) for k, v in EXPECTED.items() if n[k] != v}
        print("\nCHECK:", "all counts as recorded on 2026-12-06" if not bad else f"DIFFERENCES (got, expected): {bad}")
        if bad:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
