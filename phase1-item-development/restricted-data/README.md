# Restricted data of phase 1 (item development)

The records from which the anonymised files in [`../data/`](../data/README.md) are built. They cannot be published: the survey exports contain free-text comments and suggestions of the experts (and, in the pilot of survey 1, a name or pseudonym field), and the team spreadsheets contain the texts of copyrighted questionnaire items, excerpts of papers and the experts' suggestions.

`MANIFEST.csv` lists every file with its description, origin (LimeSurvey survey ID or Google Drive file ID), date of export or download, the scripts that read it, its size and its SHA-256 checksum.

| Folder | Content | Read by |
|---|---|---|
| `limesurvey/` | Exports of the pilot of expert survey 1 (654491), expert survey 1 (654492) and expert survey 2 (718131): responses (`results-survey<ID>.xlsx`, headers "question code. question text", answers as text, all responses) and survey structure (`limesurvey_survey_<ID>.lss`) | `data/prepare_expert_data.py`; `02_expert-survey-1/expert_survey_1.py` (response summary) |
| `llm-classification/` | The LLM classification of the literature terms (June 2025, Drive folder `250622AIPromptInputs` and sheet `250622AnalysisOfTermsLiterature400`): prompt, topics and concepts, definitions, terms with their excerpts (copyrighted), first run with manual review, second run | `data/prepare_llm_classification.py` |
| `team-sheets/` | The literature-search sheets (`UX_studies_in_VA_papers`, the four `*NumPapersUXandVA` result lists, `PapersFoundEventByYearSummary`; downloaded 2026-11-27/28, read by `data/prepare_literature.py`), the two copies of the protocol of the earlier systematic review (`SLR-protocol-PRISMA-P_*.xlsx`, PRISMA-P checklist; reference only) and the team Google Sheets downloaded as .xlsx on 2026-11-24: "Items Historic", "Task2SuggestedItemsAnalysis250127", "Task 1 - CommentsAnalysis250127" (sources of `data/raw/`), "2nd_survey_results_complete_answers" (`--check` of step 03), and two sheets kept as references of manual checks; "Items from other UX scales" (assessment of existing questionnaires, downloaded 2026-12-04; item texts of copyrighted questionnaires) | `data/prepare_item_sources.py`; `data/prepare_existing_scales.py`; `--check` of steps 02 and 03 |

The Google Sheets keep changing (some columns are `IMPORTRANGE` formulas), so the copies here, not the live sheets, are the versions that produced the published results.

## Personal data kept only in the Drive (not in this folder)

The recruitment records identify the experts (names, e-mail addresses, affiliations). No script needs them, so they are **not copied here**; they stay in the Drive, in a folder with access limited to the team, next to the restricted-data backup (`phase1-item-development/recruitment/`). Only aggregate numbers taken from them are used in the paper.

| Record | Drive ID | Personal data | Used for |
|---|---|---|---|
| Google Sheet "Experts List" (list of invited experts, surveys 1 and 2) | `15qfShiGZKFqeFeUJFUV6KSXQcV9nm52Av99qpmcoKWE` | names, e-mails, affiliations | number of experts invited (168, to be confirmed) |
| Google Sheet "Experts List - First survey" | (folder "Experts Invitation") | names, e-mails | same |
| Copies of the invitation e-mails of survey 1 (Gmail PDFs and Google Docs, January 2025) | folder "Experts Invitation" `1CDvDcTKTglPKznwAJ8P4WS0-oT4oawbf` | recipient names and e-mails | invitation text and date |
| Copy of the pilot invitation of survey 2 ("Can you help as an expert in data vis?", 16 July 2025) | `14_7PtcfSp8APGzlASiBtU0H1vi0V7AAS` | names and e-mails of the five pilot invitees | number invited to the pilot (5) |

The invitation **template** ("Survey invitation template - How to Judge the UX of Visual Analytics Systems?", Drive `1pI81JmFj0NfvW_F2OvCakOqGfexWH8PGCvAXIxqxRDE`) has no recipient data and can be published as supplemental material.

These records are kept only as long as the data-protection rules of the project allow (the consent form announces that answers are kept for five years); check with Inria's data protection officer before depositing or deleting them. They are not part of the deposit with restricted access.

## Rules

- **Never commit these files.** `.gitignore` excludes everything in this folder except this README and `MANIFEST.csv`.
- **Do not edit them.** If a file has to be replaced (for example a new export), keep the old one in the Drive archive, put the new one here, run `python restricted_data.py update phase1-item-development` from the repository root to record its new checksum, and note the change in the commit message.
- **Check them** with `python restricted_data.py verify phase1-item-development`. The preparation scripts also stop if a file is missing and warn if it differs from the manifest.
- **Back-up:** a copy of this folder is kept in the project's Google Drive, in the folder [restricted-data backup](https://drive.google.com/drive/folders/1HssOc4f1aBc2T3bSOg7UK5BqQ78Qy-Pf) (access limited to the team; one subfolder per phase, same structure as here; copy of 2026-11-27). When a file here changes, replace its copy there too. At publication the folder is deposited with restricted access.
