"""Literature search (deductive method): selection, screening, calibration and terms.

Reads the records written by data/prepare_literature.py (data/raw/literature-*.csv) and writes, in output/:
    selection-by-venue.csv           per venue: years, papers found by the UX search string, papers that also
                                     mention "visual analytics", papers screened, included
    screening-summary.csv            per source: selected, screened, included, excluded, meta-papers, heuristics, not screened
    exclusion-criteria.csv           excluded papers per exclusion criterion
    calibration-agreement.csv        agreement of the researchers on the calibration sample
    terms-by-theme.csv               the 2,072 extracted terms (input of the LLM classification) by the theme
                                     coded during the extraction and by source (Table tab:literature-themes)
    team-terms-by-theme.csv          the team table "TotalTermsByTheme" (2,600 theme labels recorded in
                                     Nov 2024; not reproducible from the current sheets, not reported)
    p3-terms-by-source.csv           the 2,072 terms of pool P3 by the source they were extracted from
    table-literature-selection.tex   LaTeX table tab:literature-selection
    table-literature-exclusion.tex   LaTeX table tab:literature-exclusion
    table-literature-themes.tex      LaTeX table tab:literature-themes
    figure-literature-flow.pdf/.png  flow of the papers from the search to the terms of pool P3

--check compares the counts with the values recorded during the review (slides of 2024 and the
control spreadsheet).

Run from the repository root:
    python phase1-item-development/01_literature-search/literature_review.py [--check]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

STEP_DIR = Path(__file__).resolve().parent
RAW = STEP_DIR.parent / "data" / "raw"
OUT = STEP_DIR / "output"

VENUE_ORDER = ["VAST", "InfoVis", "SciVis", "Vis", "TVCG (presented at VIS)", "EuroVis", "EuroVis workshops", "BELIV"]
SOURCE_ORDER = ["VAST", "IEEE VIS journal (TVCG)", "BELIV"]
SHORT_CRITERIA = {
    "The study involve the feedback of five or less participants.": "Five or fewer participants",
    "No assessment/evaluation of UX or usability was conducted.": "No UX or usability evaluation",
    "The study did not involve users.": "No users involved",
    "The experience was evaluated in a specific type of display (large display, mobile)": "Specific display type (large display, mobile)",
    "The experience mentioned is not related to user experience.": "``Experience'' not related to UX",
    "The study is related to a system/solution to support the evaluation of the UX or usability of other systems systems.": "System to support UX evaluation of other systems",
    "There is study with users but the goal is not stated.": "Goal of the user study not stated",
    "The study is focused in games": "Focused on games",
    "": "Criterion not recorded",
}
TERM_SOURCE = {"Vast Papers": "VAST", "Journal Papers": "IEEE VIS journal (TVCG)", "BelivUXVA": "BELIV",
               "Meta Papers": "Meta-papers"}
# Values recorded during the review (slides of 14 Nov 2024, p. 927; control spreadsheet), updated on
# 2026-11-30 when the last seven journal papers were screened (no. 61 included, no. 72-77: 4 excluded,
# 2 included): 305 -> 312 decided, 172 -> 175 included, 120 -> 124 excluded.
EXPECTED = {"screened VAST": 206, "screened BELIV": 29, "screened IEEE VIS journal (TVCG)": 77,
            "decided": 312, "included": 175, "excluded": 124, "P3 terms": 2072, "terms with text": 2013, "distinct terms": 1563,
            "BELIV mentioning VA": 29, "journal mentioning VA": 77}


def venue_label(row) -> str:
    if row["forum"] == "IEEE VIS journal (TVCG)":
        return "TVCG (presented at VIS)"
    if row["forum"] == "EuroVis" and row["venue"] != "EuroVis":
        return "EuroVis workshops"
    return row["venue"]


def tex(s) -> str:
    return str(s).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


def selection(hits: pd.DataFrame, scr: pd.DataFrame) -> pd.DataFrame:
    hits = hits.assign(v=hits.apply(venue_label, axis=1))
    g = hits.groupby("v").agg(year_from=("year", "min"), year_to=("year", "max"), found=("title", "size"),
                              mentions_va=("mentions_va", "sum"))
    scr = scr.assign(v=scr.apply(lambda r: r["venue"] if r["source"] != "IEEE VIS journal (TVCG)"
                                 else "TVCG (presented at VIS)", axis=1))
    g["screened"] = scr[scr["decision"] != "not screened"].groupby("v").size()
    g["included"] = scr[scr["decision"] == "included"].groupby("v").size()
    g = g.reindex([v for v in VENUE_ORDER if v in g.index]).fillna(0)
    for c in ("found", "mentions_va", "screened", "included"):
        g[c] = g[c].astype(int)
    return g.rename_axis("venue").reset_index()


def latex_selection(sel: pd.DataFrame) -> str:
    lines = [r"\begin{table}[tbp]", r"\centering",
             r"\caption{Literature search: papers found by the search string in the full texts of each venue, "
             r"papers that also mention visual analytics (VA), and papers screened and included. All VAST papers "
             r"were screened; InfoVis, SciVis, Vis and EuroVis papers were selected but not screened.}",
             r"\label{tab:literature-selection}", r"\footnotesize", r"\resizebox{\columnwidth}{!}{%",
             r"\begin{tabular}{llrrrr}", r"\toprule",
             r"Venue & Years & Found & Mention VA & Screened & Included \\", r"\midrule"]
    for _, r in sel.iterrows():
        yrs = ("--" if pd.isna(r["year_from"]) else str(int(r["year_from"])) if r["year_from"] == r["year_to"]
               else f"{int(r['year_from'])}--{int(r['year_to'])}")
        lines.append(f"{tex(r['venue'])} & {yrs} & {r['found']} & {r['mentions_va']} & {r['screened']} & "
                     f"{r['included']} \\\\")
    t = sel[["found", "mentions_va", "screened", "included"]].sum()
    lines += [r"\midrule", f"Total & & {t['found']} & {t['mentions_va']} & {t['screened']} & {t['included']} \\\\",
              r"\bottomrule", r"\end{tabular}}", r"\end{table}", ""]
    return "\n".join(lines)


def latex_exclusion(exc: pd.DataFrame, summ: pd.DataFrame) -> str:
    t = summ.drop(columns="source").sum()
    lines = [r"\begin{table}[tbp]", r"\centering",
             r"\caption{Screening of the literature (VAST, BELIV and TVCG/VIS journal papers): decisions and "
             r"reasons for exclusion.}",
             r"\label{tab:literature-exclusion}", r"\footnotesize",
             r"\begin{tabular}{lr}", r"\toprule", r"Decision & Papers \\", r"\midrule",
             f"Screened & {t['screened']} \\\\",
             f"\\quad Included & {t['included']} \\\\",
             f"\\quad Meta-papers and heuristics & {t['meta paper'] + t['heuristic']} \\\\",
             f"\\quad Excluded & {t['excluded']} \\\\"]
    for _, r in exc.iterrows():
        lines.append(f"\\qquad {r['criterion']} & {r['papers']} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


THEME_COLS = ["VAST", "IEEE VIS journal (TVCG)", "BELIV", "Meta-papers"]
NO_THEME = "No theme recorded"


def has_term(term: pd.Series) -> pd.Series:
    """Rows of the LLM input that hold a term: 58 rows had an empty term cell and one (term 1519) the
    column header "Extracted terms"; the LLM classified them as empty."""
    t = term.fillna("").astype(str).str.strip()
    return t.ne("") & t.str.lower().ne("extracted terms")


def terms_by_theme(p3: pd.DataFrame, llm: pd.DataFrame, themes13: list[str]) -> pd.DataFrame:
    """The 2,072 P3 terms by the theme coded during the extraction (as given to the LLM) and by source.
    Labels that are not one of the 13 themes (empty, "Exclude", "Fac3", a header row) are grouped."""
    m = p3.merge(llm[["term_id", "term", "original_theme"]], on="term_id", how="left")
    m = m[has_term(m["term"])]
    th = m["original_theme"].fillna("").str.strip()
    norm = {t.strip().lower(): t.strip() for t in themes13}
    m["theme"] = th.str.lower().map(norm).fillna(NO_THEME)
    m["source"] = m["source_sheet"].map(TERM_SOURCE).fillna(m["source_sheet"])
    out = m.pivot_table(index="theme", columns="source", values="term_id", aggfunc="size", fill_value=0)
    out = out.reindex(columns=THEME_COLS, fill_value=0)
    out["total"] = out.sum(axis=1)
    order = out.drop(index=NO_THEME, errors="ignore").sort_values("total", ascending=False).index.tolist()
    return out.reindex(order + ([NO_THEME] if NO_THEME in out.index else [])).rename_axis("theme").reset_index()


def latex_themes(th: pd.DataFrame, n_distinct: int, n_rows: int) -> str:
    lines = [r"\begin{table}[tbp]", r"\centering",
             r"\caption{Terms extracted from the screened papers, by the theme coded during the extraction and by "
             r"source. Each term was extracted together with the excerpt in which it appears, so a term found in "
             rf"several excerpts is counted once per excerpt ({int(th['total'].sum()):,} terms, {n_distinct:,} "
             rf"distinct). These terms, plus {n_rows - int(th['total'].sum())} rows of the extraction sheets without "
             rf"a term, were the {n_rows:,} inputs of the LLM classification (pool P3). No theme recorded: the theme "
             r"cell was empty or held another label (e.g., ``Exclude'').}",
             r"\label{tab:literature-themes}", r"\footnotesize",
             r"\begin{tabular}{lrrrrr}", r"\toprule", r"Theme & VAST & TVCG/VIS & BELIV & Meta-papers & Total \\",
             r"\midrule"]
    for _, r in th.iterrows():
        if r["theme"] == NO_THEME:
            lines.append(r"\midrule")
        lines.append(f"{tex(r['theme'])} & " + " & ".join(f"{int(r[c]):,}" for c in THEME_COLS)
                     + f" & {int(r['total']):,} \\\\")
    t = th[THEME_COLS + ["total"]].sum()
    lines += [r"\midrule", "Total & " + " & ".join(f"{int(t[c]):,}" for c in THEME_COLS) + f" & {int(t['total']):,} \\\\",
              r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def flow_figure(sel: pd.DataFrame, summ: pd.DataFrame, p3: pd.DataFrame, n_terms: int, n_distinct: int,
                n_meta: int) -> None:
    s = sel.set_index("venue")
    found, va = int(s["found"].sum()), int(s["mentions_va"].sum())
    screened = int(summ["screened"].sum())
    not_screened = s[s["screened"] == 0]
    ns_txt = "\n".join(f"{v}: {int(r['mentions_va'])}" for v, r in not_screened.iterrows())
    if int(summ["not screened"].sum()):
        ns_txt += f"\nTVCG, end of the list: {int(summ['not screened'].sum())}"
    inc, exc = int(summ["included"].sum()), int(summ["excluded"].sum())
    meta = int(summ["meta paper"].sum() + summ["heuristic"].sum())
    nodec = int(summ["not screened"].sum())
    boxes = [
        ("Full texts of IEEE VIS (incl. TVCG papers presented at VIS),\nEuroVis and BELIV papers (GROBID extraction)", None),
        (f"Found by the UX search string\n{found} papers",
         None),
        (f"Also mention “visual analytics”\n{va} papers",
         f"Mention VA, not screened\n{ns_txt}"),
        (f"Screened (VAST: all papers; BELIV and\nTVCG/VIS journal: papers mentioning VA)\n{screened} papers",
         f"Excluded {exc}\nMeta-papers / heuristics {meta}"),
        (f"Included: terms and excerpts extracted\n{inc} papers", None),
        (f"{n_terms:,} terms extracted with their excerpts ({n_distinct:,} distinct;\n"
         f"{n_meta} from meta-papers), coded in 13 themes;\nclassified with an LLM (pool P3)", None),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, len(boxes) * 1.6)
    ax.axis("off")
    y = len(boxes) * 1.6 - 0.8
    for i, (main, side) in enumerate(boxes):
        ax.text(3.6, y, main, ha="center", va="center", fontsize=8.5,
                bbox=dict(boxstyle="round,pad=0.45", fc="#eef3f8", ec="#4a6fa5", lw=1))
        if side:
            ax.text(8.6, y - 0.8, side, ha="center", va="center", fontsize=7.5,
                    bbox=dict(boxstyle="round,pad=0.4", fc="#f7f7f7", ec="#999999", lw=0.8))
            ax.annotate("", xy=(7.35, y - 0.8), xytext=(3.6, y - 0.8),
                        arrowprops=dict(arrowstyle="->", color="#999999", lw=0.8))
        if i < len(boxes) - 1:
            ax.annotate("", xy=(3.6, y - 1.18), xytext=(3.6, y - 0.42),
                        arrowprops=dict(arrowstyle="->", color="#4a6fa5", lw=1))
        y -= 1.6
    fig.savefig(OUT / "figure-literature-flow.pdf", bbox_inches="tight")
    fig.savefig(OUT / "figure-literature-flow.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the values recorded during the review")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)

    hits = pd.read_csv(RAW / "literature-search-hits.csv")
    scr = pd.read_csv(RAW / "literature-screening.csv", keep_default_na=False, na_values=[""])
    scr["exclusion_criterion"] = scr["exclusion_criterion"].fillna("")
    cal = pd.read_csv(RAW / "literature-calibration.csv")
    themes = pd.read_csv(RAW / "literature-terms-by-theme.csv")
    p3 = pd.read_csv(RAW / "literature-p3-term-sources.csv")
    llm = pd.read_csv(RAW / "literature-llm-classification.csv")

    sel = selection(hits, scr)
    sel.to_csv(OUT / "selection-by-venue.csv", index=False)

    summ = (scr.pivot_table(index="source", columns="decision", values="title", aggfunc="size", fill_value=0)
            .reindex(SOURCE_ORDER))
    for c in ("included", "excluded", "meta paper", "heuristic", "not screened"):
        if c not in summ:
            summ[c] = 0
    summ["screened"] = summ[["included", "excluded", "meta paper", "heuristic"]].sum(axis=1)
    summ["selected"] = summ["screened"] + summ["not screened"]
    summ = summ[["selected", "screened", "included", "excluded", "meta paper", "heuristic", "not screened"]].reset_index()
    summ.to_csv(OUT / "screening-summary.csv", index=False)

    exc = (scr[scr["decision"] == "excluded"]["exclusion_criterion"].map(lambda c: SHORT_CRITERIA.get(c, c))
           .value_counts().rename_axis("criterion").reset_index(name="papers"))
    exc.to_csv(OUT / "exclusion-criteria.csv", index=False)

    pairs = []
    names = [c for c in cal.columns if c.startswith("decision_")]
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = cal[cal[a].notna() & cal[b].notna()]
            pairs.append({"researchers": f"{a[9:]} / {b[9:]}", "papers_decided_by_both": len(both),
                          "agree": int((both[a] == both[b]).sum())})
    agree = pd.DataFrame(pairs)
    agree.to_csv(OUT / "calibration-agreement.csv", index=False)

    themes.to_csv(OUT / "team-terms-by-theme.csv", index=False)
    by_theme = terms_by_theme(p3, llm, themes["theme"].tolist())
    by_theme.to_csv(OUT / "terms-by-theme.csv", index=False)
    terms_p3 = p3.merge(llm[["term_id", "term"]], on="term_id", how="left")["term"]
    terms_p3 = terms_p3[has_term(terms_p3)].astype(str).str.strip().str.lower()
    n_terms, n_distinct = len(terms_p3), int(terms_p3.nunique())
    p3s = p3["source_sheet"].map(TERM_SOURCE).fillna(p3["source_sheet"]).value_counts().rename_axis("source")
    p3s.reset_index(name="terms").to_csv(OUT / "p3-terms-by-source.csv", index=False)

    (OUT / "table-literature-selection.tex").write_text(latex_selection(sel), encoding="utf-8")
    (OUT / "table-literature-exclusion.tex").write_text(latex_exclusion(exc, summ), encoding="utf-8")
    (OUT / "table-literature-themes.tex").write_text(latex_themes(by_theme, n_distinct, len(p3)), encoding="utf-8")
    flow_figure(sel, summ, p3, n_terms, n_distinct,
                int(by_theme["Meta-papers"].sum()))

    print(sel.to_string(index=False))
    print()
    print(summ.to_string(index=False))
    print()
    print(exc.to_string(index=False))
    print()
    print(agree.to_string(index=False))
    print()
    print(p3s.to_string())
    print()
    print(by_theme.to_string(index=False))

    if args.check:
        got = {"screened VAST": int(summ.set_index("source").at["VAST", "screened"]),
               "screened BELIV": int(summ.set_index("source").at["BELIV", "screened"]),
               "screened IEEE VIS journal (TVCG)": int(summ.set_index("source").at["IEEE VIS journal (TVCG)", "screened"]),
               "decided": int(summ[["included", "excluded", "meta paper", "heuristic"]].to_numpy().sum()),
               "included": int(summ["included"].sum()), "excluded": int(summ["excluded"].sum()),
               "P3 terms": len(p3), "terms with text": n_terms, "distinct terms": n_distinct,
               "BELIV mentioning VA": int(sel.set_index("venue").at["BELIV", "mentions_va"]),
               "journal mentioning VA": int(sel.set_index("venue").at["TVCG (presented at VIS)", "mentions_va"])}
        bad = {k: (got[k], v) for k, v in EXPECTED.items() if got[k] != v}
        not_traced = int((p3["source_sheet"] == "not found").sum())
        if bad or not_traced:
            sys.exit(f"--check: differences (got, expected): {bad}; P3 terms not traced: {not_traced}")
        print("\n--check: counts agree with the values recorded during the review; all P3 terms traced to "
              "VAST, BELIV, journal or meta-papers.")


if __name__ == "__main__":
    main()
