# LLM classification of the literature terms (pool P3)

The terms extracted in the literature review (2,072 rows of the extraction sheets; 2,013 hold a term, the others are empty cells and one copied header) had been coded in 13 themes of an earlier phase. To combine them with the item pool, a large language model (**Gemini**, institutional license, June 2025) reclassified each term into the topic–concepts of P0+P1+P2 (see the paper, Section "Sources combination for item generation"). The terms it could not assign were examined by the team; three new concepts and two topic-level items entered pool P3.

## What the model received

| File | Content |
|---|---|
| [`prompt_pt.md`](prompt_pt.md) | The prompt, in Portuguese, as used. [`prompt_en.md`](prompt_en.md) is an English translation for readers. |
| [`topics-concepts.csv`](topics-concepts.csv) | `TopicsConcepts.txt`: 94 rows in 24 topics, each with a topic, a concept and the identifier and statement of the item of P0+P1+P2 that exemplifies it (`concept` "\_\_" = item addressing the topic as a whole). |
| [`concepts-definition.csv`](concepts-definition.csv) | `ConceptsDefinition.txt`: definitions of 57 topics and concepts (29 filled), with their sources. Six definitions longer than 300 characters are passages quoted from papers and web pages; they are withheld here (`definition_withheld` = yes) and kept in the restricted copy. |
| — | `TermsLiterature.txt`: the 2,072 rows (2,013 terms), each with the excerpt of the paper in which it appears. Not published (the excerpts are copyrighted); the term IDs and terms are in the results below. |

The model was asked to return, for each term, a topic, a concept, a justification and, when no topic–concept fitted, "NOT FOUND" with a suggested new topic or concept.

## Results

From [`../../data/raw/`](../../data/README.md), built by `data/prepare_llm_classification.py` from the team files in `restricted-data/llm-classification/`:

- `literature-llm-classification.csv` — one row per term: term ID, term, original theme of the literature review, **first run** (topic, concept, justification, suggested new topic and concept), **manual review** (status and, when changed, the topic–concept chosen by the reviewer) and **final classification** used for pool P3.
- `literature-llm-run2.csv` — **second run** (terms 1–891), same fields as the first run.

The justifications written by the model are published; none repeats eight or more consecutive words of an excerpt.

## Reliability and manual review

[`../llm_classification.py`](../llm_classification.py) compares the two runs and summarises the manual review (outputs `llm-*.csv` in [`../output/`](../output/)). Run from the repository root:

```
python phase1-item-development/data/prepare_llm_classification.py     # only if the team files change
python phase1-item-development/01_literature-search/llm_classification.py --check
```

- **Second run.** The model was run a second time, with the same prompt and input files, on the first 891 terms in extraction order (term IDs 1–891, i.e., the terms of the first papers of the extraction list). Of the 887 terms classified in both runs with a non-empty input, **all 887** received the same topic and concept. Three terms with an empty input were "Empty" in one run and "NOT FOUND" in the other; term 891 was not classified in the second run.
- **Manual review.** One researcher reviewed **862 terms**: all terms of the themes Insights (258), Visualization tasks (198) and Visual Quality (78), 243 of the 417 terms of Understandability, all terms the model could not assign, and a few terms of other themes. The status recorded for each term (column `review_status`):

  | Status | Terms | Meaning |
  |---|---|---|
  | OK related | 568 | The model's classification was confirmed |
  | OK changed | 211 | The term was reassigned: 178 to another topic, 27 to another concept of the same topic, 6 without the new topic–concept recorded |
  | OK new concept/topic | 55 | The term was identified as a new concept or topic |
  | OK ignore | 18 | The term was set aside as not relevant to the scale (mostly terms the model could not assign, e.g. "political features", "anchoring") |
  | Other | 9 | A note without a decision; the final classification kept the model's classification for 8 of them, and one ("strategies") was marked as a new topic |
  | (topic–concept written in the status column) | 1 | The final classification kept the model's classification |
  | **Total** | **862** | |

- The final classification differs from the first run for 315 of the 2,073 rows.

## Notes on the records

- The team sheet in `Items Historic` ("P3<>P0+P1+P2", the source of `data/raw/source-p3-literature.csv`) identifies the terms by the ID given to the model ("AI INPUT - Term ID"). There, term 662 ("awareness") carries the ID 62 by mistake, and term 1429 (empty) is absent; this is why the 2,072 terms of P3 correspond to 2,073 rows here. The final classifications agree, except for that term.
- The model's output marks topic-level items as "\_Topic"; the files here use "\_\_", as the team sheets.
