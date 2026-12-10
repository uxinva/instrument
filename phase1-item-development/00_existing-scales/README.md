# Step 00: Assessment of existing UX questionnaires

Before any item was written (May 2024), the team asked whether a new scale was needed or an existing one could be adapted. It compiled existing UX questionnaires and judged, factor by factor, which aspects of user experience they cover and which are relevant to visual analytics (VA). This step reproduces the counts of that assessment and the tables of the paper.

The assessment fed three later steps:

1. **The decision to develop a new scale.** The retained factors were grouped into themes; three themes central to VA (insights, collaboration, visualization tasks) had no factor in any questionnaire and came only from visualization heuristics.
2. **The coding frame of the literature review.** The 13 themes are the themes used to code the terms extracted from the VA papers ([step 01](../01_literature-search/README.md), `terms-by-theme.csv`).
3. **Source P2 of the item pool.** In April 2025 the items of the questionnaires were classified again, item by item, against the topics and concepts of P0+P1 ([step 04](../04_item-flow/README.md)). Items of other questionnaires were used as evidence for concepts, not copied: an item could be relevant even when its wording was specific to another domain (the Intrinsic Motivation Inventory items refer to a basketball game).

## Questionnaires

| Source of the selection | Questionnaires |
|---|---|
| Perrig et al. 2024, the "top ten" scales of CHI 2019–2022 (13 because of ties) | SUS, UEQ, NASA-TLX, USE, Power User Scale, AttrakDiff, IMI, IPQ, Trust between People and Automation (Jian et al.), Presence Questionnaire (PQ/ITQ, Witmer & Singer), PXI, SAM, UX of recommender systems |
| Darin et al. 2019, catalog of 116 UX evaluation instruments | 12 of the questionnaires are in the catalog: eight of the list above (UEQ, USE, AttrakDiff, IMI, IPQ, Jian et al., PQ/ITQ, SAM) and four added from it (QUIS, SUMI, PSSUQ, SUPR-Q) |
| Prior work and van Willigen 2019 (meCUE examined for data visualization) | meCUE |
| Visualization research | PREVis, BeauVis, VisEngage |

The selection from Darin's catalog was a team judgement (recorded 2026-12-06): self-report scales or questionnaires covering facets relevant to VA systems (usability, pragmatic and hedonic quality, satisfaction, intrinsic motivation, presence/immersion, affect, trust). Instruments with other data-collection formats, or aimed at very specific domains or audiences, were left out.

## Procedure recorded in the team sheet

- Five researchers (A = Anne-Flore, F = Florent, EL = Eliane, EM = Emanuele, P = Petra) judged each factor, each in their own sheet: relevant, relevant with adaptations, partially relevant, not relevant for VIS. The categories were not the same for all researchers, so only the consensus is reported, not agreement statistics.
- The consensus (INCLUDE, MAYBE, EXCLUDE) was agreed in team meetings. All 17 MAYBE factors had split judgements; the column "Discussion" marks with NOK the factors whose consensus was discussed or changed, but it is not a complete record of the discussion.
- The retained factors were grouped into themes through a **mapping study** (sheet "Themes - Scales analysis", named "Themes Consolidation" until 2026-12-07; its first draft is "OLD-Factors Consolidation"). For each theme the team chose main factors, mapped to them the corresponding factors of the other questionnaires, which often name similar constructs differently (e.g., Perspicuity in the UEQ, Ergonomic quality in AttrakDiff), and the elements of visualization heuristics and guidelines (Scholtz; Adagha et al.; Wall et al.; Scapin and Bastien; Freitas et al.; Shneiderman), and wrote a working definition and observations for some themes (e.g., the levels of situation awareness, the ISO 9000 distinction between efficiency and effectiveness, the definition of an insight by Saraiya et al.). Ten themes group questionnaire factors; the heuristics fit nine of them and added three (Insights, Collaboration, Visualization tasks): 13 themes. The sheet "Themes - final (2024)" (formerly "Sheet21") lists the final themes.

## Decisions applied by the script

The sheet is read as it is; these decisions are written in `existing_scales.py` (constants at the top) and in the phase context:

| Case | Decision |
|---|---|
| Rows without a factor name and without a consensus | Item rows, not factors |
| Trust between People and Automation (Jian et al.) | Unidimensional: one factor, "(single factor)" |
| Second entry "Presence (include Presence and Immersive tendency …)" | Repeats the Presence Questionnaire (PQ and ITQ): same questionnaire, not counted again |
| Row whose scale cell holds "With the help of the word pairs …" (factor "Ergonomic quality") | AttrakDiff row with its instruction text in the scale cell (counted as UEQ in step 04 before 2026-12-06) |
| IMI "Perceived competence" (no consensus in the sheet) | INCLUDE, team decision of 2026-12-06, as the other IMI factors and its five items |
| PREVis, BeauVis, VisEngage | Assessed at item level only (no factor judgements) |
| SUMI "Global", SUPR-Q "Overall Quality" | Global scores, not assessed |

## Data

From [`../data/raw/`](../data/README.md): `existing-scales-ratings.csv` and `existing-scales-themes.csv` (built by `data/prepare_existing_scales.py` from the Google Sheet "Items from other UX scales" in `restricted-data/team-sheets/`), and `source-p2-scales.csv` and `item-pool.csv` (built by `data/prepare_item_sources.py` from "Items Historic"). Item texts, comments and justifications are not copied: the item texts are copyrighted and the comments quote them.

## Run

From the repository root:

```
python phase1-item-development/data/prepare_existing_scales.py   # only if the spreadsheet changes
python phase1-item-development/00_existing-scales/existing_scales.py --check
```

`--check` compares the counts with the values recorded in the phase context on 2026-12-06.

## Outputs (`output/`)

| File | Content |
|---|---|
| `questionnaires.csv` | The 21 questionnaires: source of the selection, factors and their decisions, P2 items and their classification |
| `factors.csv` | One row per row group of the sheet: questionnaire, factor, normalised judgement of each researcher (R relevant, P partially, N not relevant), `split`, consensus, discussion mark, `status` (factor or why not), `decision` and its `basis` |
| `factor-decisions-summary.csv` | Counts by status, basis and decision |
| `theme-factor-mapping.csv` | The mapping study: theme, main factor and the questionnaire it comes from, and each corresponding questionnaire factor or heuristic element (short names; typos and separators of the sheet corrected for display). The working definitions and observations are not copied (they quote other sources); `has_definition` and `has_observation` flag the rows that have them |
| `factors-mapped-to-themes.csv` | The judged factors with their decision and whether they appear in the mapping study (`mapped`) |
| `table-theme-factor-mapping.tex` | `tab:theme-factor-mapping` (`table*`, appendix; needs `\usepackage{array}`): the mapping study |
| `themes.csv` | The 13 themes: number of questionnaire factors, questionnaires and visualization heuristics grouped in each |
| `final-items-equivalents.csv` | For each of the 13 items of the validated scale, the P2 items (INCLUDE or MAYBE) mapped to the same P0+P1 concept (topic for topic-level items), by questionnaire. P40-26-A is matched through P0-26, from which it was derived |
| `p2-coverage-summary.csv` | P2 items by classification and mapping: existing concept, new concept, other |
| `table-existing-scales.tex` | `tab:existing-scales` (appendix): questionnaires, source, factor decisions, P2 items |
| `table-existing-scales-themes.tex` | `tab:existing-scales-themes` (`table*`): themes, the questionnaires and heuristics behind them |
| `table-final-items-equivalents.tex` | `tab:final-items-equivalents` (`table*`, appendix): equivalents of the final items in other questionnaires |
| `final-items-equivalents.html` | Interactive version of the same table (written by `equivalents_page.py`): items and matrix views, filters by scale, questionnaire, group and classification; no item texts of other questionnaires |
| `theme-factor-mapping.html` | Interactive version of `tab:theme-factor-mapping` (written by `mapping_page.py` from the CSV outputs; run `existing_scales.py` first): Themes, Matrix and Factors views (including the factors that were not mapped), filters by theme, source and decision |
| `summary.txt` | The numbers quoted in the paper |

## Results (2026-12-06)

- 21 questionnaires: 13 from Perrig et al. (8 of them also in Darin's catalog), 4 only from Darin's catalog, meCUE, and 3 from visualization research.
- 104 factors. 86 with a decision (INCLUDE 54, MAYBE 17, EXCLUDE 15) in the 18 questionnaires assessed at factor level; 16 factors of the three visualization scales assessed at item level only; 2 global scores.
- 13 themes; Insights, Collaboration and Visualization tasks come only from the visualization heuristics. Mapping study: 25 main factors in the 13 themes, with 73 mappings of questionnaire factors (18 questionnaires) and 38 heuristic elements. The 73 mappings involve 65 distinct judged factors, because a factor can be mapped to more than one theme (AttrakDiff "Ergonomic quality" to five), split (NASA-TLX "Temporal demand" into pressure and pace) or combined ("Performance + Effort"); `theme-factor-mapping.csv` gives the judged factor(s) and decision of each element. The 65 are 53 INCLUDE, 9 MAYBE and 3 EXCLUDE (NASA-TLX Temporal demand, IMI Tension-pressure, Recommender Perceived recommendation quality; each had at least one "relevant" judgement). Not mapped: IMI Perceived competence (INCLUDE, decided only on 2026-12-06) and 8 MAYBE factors (five PXI game factors, meCUE Intention to use and Product loyalty, SUPR-Q Loyalty).
- P2 (472 items): 420 classified INCLUDE or MAYBE; 238 of these were mapped to a concept already in P0+P1 (relevant, but already covered) and 78 suggested new concepts, from which the 16 P2 items of the pool were written.
- All 13 items of the validated scale have, at concept level, items in other questionnaires (from 1 item for P0-67 undo/redo and P0-98 visual representation, QUIS, to 16 for P0-26 ease of use). No P2 item entered the scale, because the concepts it shared with P0 and P1 were already represented there; this does not mean the questionnaires were irrelevant.
