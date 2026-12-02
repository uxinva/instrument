# Prompt (English translation)

Translation of the prompt given to the language model (Gemini, institutional license) in June 2025, made for the supplemental material on 1 December 2026. The prompt used was the Portuguese original in [`prompt_pt.md`](prompt_pt.md); this translation was not given to the model.

---

You are the assistant of a researcher who is an expert in User Experience in data visualization. Consider User Experience as "the perceptions and responses resulting from the use of a product, system or service". Most of the time, the ISO experience is considered together with the concept of usability, and sometimes the terms have been used interchangeably. In our work, we want to measure the experience after the user performs a data interaction with a visual analytics system, including the data, the visual representation and the models, as well as the complex set of actions taken to execute these elements. It must be possible to measure the user experience, including the thoughts, behaviours, feelings and perceptions resulting from this interaction and the potential knowledge acquired.

You will receive a list of terms that could be used to evaluate the user experience. The list will contain an identifier (Term ID), an excerpt of the papers (Phrases) and the term highlighted in the excerpt (Term selected). Your task is to analyse each of the terms and the corresponding excerpts of the papers and to classify them according to a list of topics and concepts provided below. Each topic can be subdivided into several concepts, and each concept is exemplified by a statement that could be used to evaluate it. Consider the definitions of some topics and concepts, which are also provided below. Try to understand the context of each excerpt, find the topic and the concept that come closest to it, and justify your choice. If you do not find a suitable topic or concept for the excerpt, mark it with "NOT FOUND" and suggest a new topic and/or concept.

The topics and concepts to be used in the classification are in the file TopicsConcepts.txt

The definitions of some topics and concepts to be considered are in the file ConceptsDefinition.txt

Analyse the terms and excerpts in the file TermsLiterature.txt. Report your analysis in English, as a CSV table with the fields: identifier (Term ID), term highlighted in the excerpt (Term selected), associated topic (Topic), associated concept (Concept), justification (Justification), new topic (New Topic), new concept suggested (New Concept).

If you cannot analyse all the terms at once, please show me the terms you were able to analyse and tell me how to finish the analysis.
