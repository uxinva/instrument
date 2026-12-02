# Step 01: Literature search (deductive method)

Systematic search of the visualization literature for the terms used to evaluate the user experience (UX) of visual analytics (VA) systems. Its terms, reclassified with a large language model, are pool **P3** of the item pool (see [step 04](../04_item-flow/README.md)).

## Protocol

The review reused and adapted the protocol of the team's earlier systematic review on UX evaluation in visual analytics (Eliane Victorelli and Maria Cristina Ferreira de Oliveira, 2023), written as a PRISMA-P 2015 checklist (objectives, eligibility criteria, information sources, search strategy, data extraction and quality assessment). That protocol targeted evaluation metrics; for this step the search string, the inclusion and exclusion criteria and the extraction were redefined to target statements about the experience of use (see the [extraction procedure](extraction-procedure.md)). The calibration of the screening follows Kitchenham and Charters (2007). The two versions of the earlier protocol (October 2023 and January 2024) are kept in `restricted-data/team-sheets/` as references (`SLR-protocol-PRISMA-P_*.xlsx`; see its `MANIFEST.csv`); they contain no data of participants and can be released as supplemental material.

## How the papers were found (2024)

- **Corpus.** Full texts of the papers of IEEE VIS (VAST, InfoVis, SciVis, Vis), of the TVCG papers presented at IEEE VIS, of EuroVis (and its workshops) and of BELIV, extracted from the PDFs with GROBID (TEI XML) and kept on the team NAS (`Z:\Proceedings\...`, not in this repository). The years present in the search results are in `output/selection-by-venue.csv`.
- **Search string.** A first search for "experience" anywhere in the text returned about 5,000 papers, most of them irrelevant. A [word tree](word-tree/README.md) of the expressions with "experience" showed which ones refer to the experience of using a system. The final query (18 June 2024) requires, **in the same paragraph**, one term of each block (case-insensitive substring match):
  - UX terms: "user experienc", " UX ", "usability", "experience using", "experience of interacting", "experience of using", "experience with the system", "experience with the tool", "interactive experience", "experience working with"
  - evaluation terms: "likert", "question", "metric", "interview", "eval", "assess", "user study", "usability study", "participant", "expert", "end user", "recruit"
- **Script.** [`search/search_vis_papers.py`](search/search_vis_papers.py): notebook by Petra Isenberg and Tingying He (2021), edited by Anne-Flore Cabouat (2023) and by Eliane (2024). It was run for each venue, and again with the query "visual analytics"; a paper "mentions VA" when it is found by both searches. The script is kept as a record: re-running it today on the NAS could give different numbers (new extractions, new years), so the result lists of 2024 (the team sheets `*NumPapersUXandVA`) are the reference.

## Screening and extraction (2024–2025)

The papers were screened and their terms extracted following the [extraction procedure](extraction-procedure.md) (exclusion criteria, five or fewer participants, terms, excerpts and themes). The extraction covered all **VAST** papers found by the search (206), and the **BELIV** (29) and **TVCG/VIS journal** (77) papers that mention VA. The InfoVis, SciVis, Vis and EuroVis papers that mention VA were selected but not screened: no term of pool P3 comes from them (all 2,072 rows of pool P3 are traced to VAST, BELIV, journal or meta-papers by `data/prepare_literature.py`).

Calibration: before the extraction, the researchers screened the same sample of papers (sheets "Eliane", "Petra", "Emanuele" of the control sheet). Eliane and Petra both decided 12 papers and agreed on all 12 (`output/calibration-agreement.csv`).

## Data

From [`../data/raw/`](../data/README.md), built by `data/prepare_literature.py` from the team sheets in `restricted-data/team-sheets/` (see its `MANIFEST.csv`): `literature-search-hits.csv` (1,061 papers found by the UX query, with venue, year, title, DOI and whether they mention VA), `literature-screening.csv` (312 papers with decision, exclusion criterion and number of participants), `literature-calibration.csv`, `literature-terms-by-theme.csv`, `literature-p3-term-sources.csv`. Abstracts, excerpts and extracted terms are not copied (copyright).

## Run

From the repository root:

```
python phase1-item-development/data/prepare_literature.py                   # only if the team sheets change
python phase1-item-development/01_literature-search/literature_review.py --check
python phase1-item-development/data/prepare_llm_classification.py          # only if the LLM files change
python phase1-item-development/01_literature-search/llm_classification.py --check
```

`--check` compares the counts with the values recorded during the review (slide of 14 November 2024; control sheet), updated on 30 November 2026 (see below): 206 VAST, 29 BELIV and 77 journal papers screened; 312 decided; 175 included; 124 excluded; 2,072 inputs of the LLM classification (pool P3), all traced to a screened source, of which 2,013 hold a term (1,563 distinct).

## Outputs (`output/`)

| File | Content |
|---|---|
| `selection-by-venue.csv`, `table-literature-selection.tex` | Per venue: years, papers found, mentioning VA, screened, included (`tab:literature-selection`) |
| `screening-summary.csv` | Per source: selected, screened, included, excluded, meta-papers, heuristics, not screened |
| `exclusion-criteria.csv`, `table-literature-exclusion.tex` | Decisions and reasons for exclusion (`tab:literature-exclusion`) |
| `calibration-agreement.csv` | Papers decided by two researchers and agreement |
| `terms-by-theme.csv`, `table-literature-themes.tex` | The 2,013 extracted terms by the theme coded during the extraction (13 themes) and by source (`tab:literature-themes`) |
| `team-terms-by-theme.csv` | The team table "TotalTermsByTheme" (2,600 theme labels; not reported, see below) |
| `p3-terms-by-source.csv` | The 2,072 rows of pool P3 (2,013 terms) by source |
| `figure-literature-flow.pdf` / `.png` | Flow of the papers from the search to pool P3 (PRISMA-like) |
| `llm-run-agreement.csv`, `llm-run-differences.csv` | LLM classification: terms classified in both runs and agreement (887 of 887), and the differences |
| `llm-manual-review.csv`, `llm-review-by-theme.csv`, `llm-review-changes.csv` | Manual review of the LLM classification: status counts, terms reviewed per theme, changes to another topic or concept |

## Results

| Venue | Found | Mention VA | Screened | Included |
|---|---|---|---|---|
| VAST (2006–2020) | 206 | 185 | 206 | 122 |
| InfoVis, SciVis, Vis | 429 | 151 | 0 | 0 |
| TVCG papers presented at VIS (2011–2022) | 129 | 77 | 77 | 43 |
| EuroVis and workshops | 229 | 101 | 0 | 0 |
| BELIV (2006–2020) | 68 | 29 | 29 | 10 |
| **Total** | **1,061** | **543** | **312** | **175** |

Screening: 312 papers, 175 included, 124 excluded (five or fewer participants 59, no UX or usability evaluation 49, no users 7, other 9), 13 meta-papers or heuristics. Terms: the LLM classification (pool P3) received 2,072 rows of the extraction sheets (VAST 1,402, journal 385, BELIV 151, meta-papers 134); 58 rows had an empty term cell and one held the column header, so **2,013 terms** were extracted (1,563 distinct: a term is recorded once per excerpt). By the theme coded during the extraction: Understandability 417, Insights 258, Satisfaction 235, …; 34 without one of the 13 themes.

**Why Table `tab:literature-themes` no longer reports 2,600.** The team table "TotalTermsByTheme" (2,600 theme labels: VAST 1,927, BELIV 251, journal 422; recorded on the slide of 14 November 2024) counts the "Theme" column of the extraction sheets with `COUNTIF`. The same formulas on the current sheets give 1,832 (VAST 1,302, BELIV 148, journal 382), and the rows sent to the LLM in 2025 do not match the current sheets either; the sheets were reorganized after November 2024 and the change is not recorded. Since the 2,600 cannot be reproduced, the paper counts one unit throughout: the 2,013 terms given to the LLM, by their coded theme.

**Update of 30 November 2026.** Seven journal papers (no. 61 and 72–77 of the sheet "Journal Papers", the end of the list) had no decision in the control sheet. No. 61 had its terms extracted and was included; Eliane screened no. 72–77 from the full texts: 72, 73 and 75 excluded (five or fewer participants: 4, 5, 5), 74 excluded (no users), 76 and 77 included (24 and 23 participants). The decisions are applied by DOI in `DECISION_CORRECTIONS` (`data/prepare_literature.py`), so the recorded copy of the sheet is unchanged. The terms of no. 76 and 77 were not extracted, because pool P3 had already been built. Counts: 305 decided / 172 included / 120 excluded in the 2024 records → 312 / 175 / 124.

**TVCG papers presented at VIS.** The result list of these papers (`VisJournalNumPapersUXandVA`) comes from two folders of the NAS: `TVCG-up-to-2021` (93 papers, labelled "TVCG" and given the year 2021 in the sheet) and `2022-journal-talks` (36 papers, labelled "Vis"). Both hold TVCG papers presented at IEEE VIS, so the scripts report them as one venue, "TVCG (presented at VIS)", and take the year from the TVCG DOI (10.1109/tvcg.YYYY.…): 2011–2022. Before 1 December 2026 the selection table showed them as two rows ("TVCG" 93/56, "Vis (journal)" 36/21) with the folder year.

**Differences from the 2024 slides.** The slides count 333–355 VisWeek papers mentioning VA (here 336, plus the 21 VAST papers that do not mention VA but were screened because VAST is a VA venue) and 94 EuroVis papers (here 101, counted by file path in the two result lists; the team count may exclude front matter or late duplicates). These counts do not affect the screened papers.

**Open point (to confirm with Emanuele).** Whether EuroVis papers were screened directly in the catalogue tool (`crabvis01.dc.ufc.br/uxinva`) without being exported to the control sheet. Their terms are not in pool P3 in any case.

## Other files

- [`llm-classification/`](llm-classification/README.md): the LLM classification of the 2,072 rows (2,013 terms) into the topic–concepts of the item pool (pool P3): prompt (original and English translation), the list of topics and concepts and the definitions given to the model, and how the results, the second run and the manual review are recorded.

- [`word-tree/`](word-tree/README.md): the word tree of "experience" used to refine the search string (record of May 2024).
- [`extraction-procedure.md`](extraction-procedure.md): the screening and extraction protocol.
- `restricted-data/team-sheets/SLR-protocol-PRISMA-P_*.xlsx`: the PRISMA-P protocol of the earlier review from which this protocol was adapted.
