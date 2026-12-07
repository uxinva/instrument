# Phase 1 data

Anonymised data of the assessment of existing questionnaires, the literature search, the expert surveys and the item sources, built by four scripts. Their inputs are in [`../restricted-data/`](../restricted-data/README.md), which is never committed (files, origins and checksums in its `MANIFEST.csv`):

- [`prepare_existing_scales.py`](prepare_existing_scales.py) reads the team Google Sheet "Items from other UX scales" (downloaded as .xlsx into `../restricted-data/team-sheets/`): the factor judgements of the five researchers and their consensus (sheet "All Scales Topics Relevance") the mapping study behind the themes (sheet "Themes - Scales analysis", named "Themes Consolidation" until 2026-12-07) and the final themes (sheet "Themes - final (2024)", named "Sheet21" until 2026-12-07). Item texts, comments and justifications are not copied.
- [`prepare_literature.py`](prepare_literature.py) reads the team sheets of the literature search (`../restricted-data/team-sheets/`: `UX_studies_in_VA_papers` and the four `*NumPapersUXandVA` result lists) and the sheet "P3<>P0+P1+P2" of "Items Historic". Abstracts, excerpts and extracted terms are not copied.
- [`prepare_expert_data.py`](prepare_expert_data.py) reads the LimeSurvey exports (`restricted-data/limesurvey/results-survey<ID>.xlsx`, `limesurvey_survey_<ID>.lss`). They contain dates, Response IDs, a name or pseudonym field (pilot of survey 1) and free-text comments and suggestions; none of these are copied.
- [`prepare_item_sources.py`](prepare_item_sources.py) reads the team Google Sheets "Items Historic", "Task2SuggestedItemsAnalysis250127" and "Task 1 - CommentsAnalysis250127", downloaded as .xlsx into `../restricted-data/team-sheets/`. The texts of the scale items (P1, P2), the paper excerpts (P3), the expert suggestions and comments are not copied.

Only submitted survey responses are kept. Experts are coded in increasing Response ID order: `A01`… (survey 1), `AP1`… (pilot of survey 1), `E01`… (survey 2). The order is kept because the 2025 analysis of survey 2 computed the mode in that order (see [`../03_expert-survey-2/README.md`](../03_expert-survey-2/README.md)).

| Survey | LimeSurvey ID | Dates | Submitted |
|---|---|---|---|
| Pilot of expert survey 1 | 654491 | 8–12 Dec 2024 | 4 |
| Expert survey 1 (topic relevance; missing topics) | 654492 | 16–23 Jan 2025 | 37 |
| Expert survey 2 (statement relevance; includes its pilot) | 718131 | 16 Jul – 1 Sep 2025 | 32 |

## Files

| File | Content |
|---|---|
| `raw/existing-scales-ratings.csv` | one row per (questionnaire, factor) of the sheet "All Scales Topics Relevance", as written there: `questionnaire`, `factor` (empty for item rows without a factor name), `item_rows`, `rating_A`, `rating_F`, `rating_EL`, `rating_EM`, `rating_P` (A = Anne-Flore, F = Florent, EL = Eliane, EM = Emanuele, P = Petra), `consensus`, `discussion` |
| `raw/existing-scales-themes.csv` | sheet "Themes - final (2024)": `theme`, `main_factor`, `source_type` (questionnaire, vis-heuristics, note), `source`, `element` (factor or heuristic), `sheet_row` |
| `raw/existing-scales-theme-mapping.csv` | sheet "Themes - Scales analysis": `sheet_row`, `theme`, `main_factor`, `main_factor_source` (questionnaire of the main factor, or a note for the themes from the heuristics), `source_type` (questionnaire, vis-heuristics), `source`, `element` (factor or heuristic element mapped to the main factor), `has_observation`, `has_definition` (the texts are not copied) |
| `raw/literature-search-hits.csv` | papers found by the UX search query: `forum`, `venue`, `year`, `title`, `doi`, `mentions_va` |
| `raw/literature-screening.csv` | papers of the screening sheets: `source`, `venue`, `year`, `title`, `doi`, `decision` (included, excluded, meta paper, heuristic; seven decisions missing in the sheet are added by `DECISION_CORRECTIONS` in `prepare_literature.py`), `exclusion_criterion`, `n_participants` |
| `raw/literature-calibration.csv` | calibration sample: `title`, decision of each researcher |
| `raw/literature-terms-by-theme.csv` | term occurrences per theme and source (team table "TotalTermsByTheme") |
| `raw/literature-p3-term-sources.csv` | `term_id` of each P3 term and the sheet (source) its excerpt comes from |
| `raw/literature-llm-classification.csv` | LLM classification of the terms (built by `prepare_llm_classification.py`): `term_id`, `term`, `original_theme`, first run (`run1_topic`, `run1_concept`, `run1_justification`, `run1_new_topic`, `run1_new_concept`), manual review (`review_status`, `review_topic_concept`), `final_topic_concept` |
| `raw/literature-llm-run2.csv` | Second run of the LLM classification (terms 1–891): `term_id`, `term`, `topic`, `concept`, `justification`, `new_topic`, `new_concept` |
| `raw/literature-term-papers.csv` | Paper of each literature term: `term_id`, `paper` (title, or the reference of a meta-paper source), `venue`, `year`, `doi` (from `literature-screening.csv`), `kind`; written by `prepare_llm_classification.py` (run `prepare_literature.py` first) |
| `codebook/expert-survey-1_topics.csv` | `topic` (S01–S15), LimeSurvey code, `name`, the wording shown to the experts |
| `codebook/ueqplus-items.csv` | Adjective pairs of the UEQ+ scales rated in survey 1 (English translation): `scale`, `frame`, `negative`, `positive`, `team_positive` (wording of the team sheet when it differs), `source`, `note`. From the UEQ+ Handbook, version 5 (2023), except two Attractiveness items of the original UEQ (unattractive / attractive, unlikable / pleasing) that the team used and showed to the experts in survey 1. The team sheet writes Novelty "cutting edge" where the handbook and survey 1 have "leading edge". Efficiency "cluttered / organized" and Perspicuity "confusing / clear" are printed with the poles reversed in version 5; the German originals confirm the order used here |
| `raw/expert-survey-1_ratings.csv` | `expert` and one column per topic, 1 = never … 5 = always relevant |
| `raw/expert-survey-1_participants.csv` | `expert`, `gender`, `years_experience_va`, `expertise_usability_evaluation`, `expertise_va_system_design` |
| `raw/expert-survey-1_comment-counts.csv` | comments per topic (texts not included) |
| `raw/expert-survey-1_suggestion-counts.csv` | Task 2 answers per expert (texts not included) |
| `raw/expert-survey-1_comment-coding.csv` | `comment_id`, `topic`, `topic_name`, `rating`, and 0/1 per code (specific item, reason for importance, reason for irrelevance, trade-off, depends on context, interpretation, difficulty in rating, overlap with another topic, new item suggested); one row per coded segment; from "Task 1 - CommentsAnalysis250127" (texts not included) |
| `raw/expert-survey-1_task2-coding.csv` | `segment`, `task2_answer`, item-or-topic and concept of coder A and coder B, consolidation `status`; from the same workbook (texts not included) |
| `raw/expert-survey-1-pilot_ratings.csv` | pilot: `expert` and one column per topic |
| `codebook/expert-survey-2_statements.csv` | `statement` (LimeSurvey code), `team_code` (e.g. `P0-12-A`), `text`, `display_order` |
| `raw/expert-survey-2_ratings.csv` | `expert` and one column per statement, 1–5 |
| `raw/expert-survey-2_participants.csv` | `expert`, `pilot` (1 = pilot reviewer, kept), profile columns as in survey 1, `completion_minutes` (LimeSurvey total time), `general_comment` (1 = wrote a general comment; text not included) |
| `raw/expert-survey-2_responses.csv` | responses `started` and `submitted` |
| `raw/expert-survey-2_comment-counts.csv` | comments per statement (texts not included) |
| `raw/item-history.csv` | `item`, `stage_order`, `stage`, `present`, `optional`, `text`, `decision` (team label) |
| `raw/item-pool.csv` | the 95 items of the merged pool: `item`, `source` (P0–P3), `topic`, `concept`, `optional` |
| `raw/source-p0-suggestions.csv` | P0: `item`, Task 2 answer number, `concept`, `topic`, `status`, `outcome` |
| `raw/source-p1-ueqplus.csv` | P1: UEQ+ scale, `ueqplus_item` (item as in the team sheet: frame + positive adjective), `ueqplus_pair` (negative / positive adjective, English translation), `pair_source`, recommendation, new concept, related P0 topic and concept |
| `raw/source-p2-scales.csv` | P2: questionnaire, subscale, classification, topic and concept mapping |
| `raw/source-p3-literature.csv` | P3: term id, term, final topic-concept, AI topic-concept, review status |
| `raw/concept-occurrences.csv` | occurrences of each topic-concept in P0, P1, P2, P3 |

## Run

From the repository root, with the inputs in `phase1-item-development/restricted-data/` (the scripts warn if a file differs from the version in `MANIFEST.csv`):

```
python phase1-item-development/data/prepare_literature.py
python phase1-item-development/data/prepare_expert_data.py
python phase1-item-development/data/prepare_item_sources.py
python phase1-item-development/data/prepare_existing_scales.py
```

## Team-only file (not committed)

`prepare_item_sources.py` also writes `../tmp-data/item-origins-team.csv`: the origin of each of the 95 items of the merged pool (sheet "P0+P1+P2+P3" of "Items Historic"), with the texts that are not published (the experts' suggestions, the items of copyrighted questionnaires). It is read by `04_item-flow/item_history_page.py --team`. `tmp-data/` is in `.gitignore`; do not move these files elsewhere.
