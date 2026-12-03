# Word tree of "experience" (historical record)

Exploratory aid used in May 2024 to refine the search string of the literature search (step 01). It shows the most frequent words before and after "experience" in IEEE VIS papers, which separated the expressions about user experience (e.g. *experience with the tool*, *experience of using*, *experience working with*) from irrelevant uses (e.g. *years of experience*, *prior experience*, *based on our experience*). The UX expressions became the first group of the final search string (see [`../README.md`](../README.md)).

| File | Content |
|---|---|
| `word_tree_experience.gv.png` | The word tree (27 May 2024) |
| `experience.gv` | Its Graphviz source |
| `word_tree.py` | The script that drew it (`wordtree` package + Graphviz) |
| `clean_word_tree.py` | Cleans the recorded tree and draws it again (the figure of the paper) |
| `experience-clean.gv`, `word-tree-experience-clean.pdf`, `.png` | The cleaned tree (written by `clean_word_tree.py`) |

**Corpus.** The full texts of the IEEE VIS 2021 papers, as XML files extracted with GROBID, on the team NAS (`Z:\Proceedings\VisWeek\Vis-all_full_paper_pdfs-text-extraction-results\Vis-2021`). The script reads the raw XML, so some branches of the 2024 tree contain XML residues (e.g. `<ref type="bibr"`).

**Cleaned figure (paper).** `clean_word_tree.py` reads `experience.gv` (it does not re-run the search) and removes the XML residues: the branch *experience <ref type="bibr"* (the citation marker after "experience"), the tag prefix of `type="main">displayed`, and the entity of `users&apos;`. It also repairs the branch *and behavior: the case*, which Graphviz had drawn as loose words because of the colon in the node names. The words, their font sizes and the other branches are those of 2024. Needs Graphviz (`dot`):

```
python phase1-item-development/01_literature-search/word-tree/clean_word_tree.py
```

**Not meant to be re-run.** No result of the paper depends on the tree. Re-running the script today would probably give a different tree: the NAS extractions may have changed, the versions of `wordtree` and Graphviz were not recorded, and the input folder was edited by hand. The figure and its source are kept as they were produced.
