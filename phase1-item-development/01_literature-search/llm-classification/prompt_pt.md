# Prompt (original, Portuguese)

Prompt given to the language model (Gemini, institutional license) for the classification of the literature terms, June 2025. Transcribed from the team file `250621PromptComplete2000terms.docx` (restricted copy: `restricted-data/llm-classification/`); only line breaks and spaces were normalised. An English translation is in [`prompt_en.md`](prompt_en.md). The three files it refers to are described in the [README](README.md).

---

Você é o assistente de um pesquisador especialista em Experiência do Usuário em visualização de dados. Considere que a Experiência do usuário  como "as percepções e respostas resultantes do uso de um produto, sistema ou serviço". Na maioria das vezes, a experiência ISO é considerada em conjunto com o conceito de usabilidade, e às vezes o termo tem sido usado de forma intercambiável. Em nosso trabalho, gostamos de mensurar a experiência após o usuário realizar uma interação de dados com um sistema de análise visual, incluindo os dados, a representação visual e os modelos, bem como o conjunto complexo de ações tomadas para executar esses elementos. Deve ser possível mensurar a experiência do usuário, incluindo os pensamentos, comportamentos, sentimentos e percepções resultantes dessa interação e o conhecimento potencial adquirido.

Você receberá uma lista  de termos que poderiam ser utilizados para avaliar a experiência do usuário. A lista conterá  identificador (Term ID),  recorte do artigos (Phrases) e termo destacado no recorte (Term selected).  Sua função é analisar cada um dos termos e respectivos recortes de artigos enviados e classificá-los de acordo com uma lista de tópicos e conceitos fornecida a seguir.  Cada tópico pode ser sub-dividido em diversos conceitos e o conceito é exemplificado com uma frase que poderia ser usada para avalia-lo. Considere a definição de alguns tópicos e conceitos que também é fornecida abaixo. Tente entender o contexto de cada recorte e encontre o tópico e o conceito que mais se aproxima dele e justifique. Se você não encontrar um tópico ou conceito adequado para o recorte, sinalize com “NOT FOUND” e sugira um novo tópico e/ou conceito.

Os tópicos e conceitos para serem usados na classificação estão no arquivo TopicsConcepts.txt

A definição de alguns tópicos e conceitos a ser considerada estão no arquivo ConceptsDefinition.txt

Analise os termos e recortes que constam do arquivo TermsLiterature.txt. Informe a análise que você fez em inglês e no formato de tabela csv com os campos: identificador (Term ID), termo destacado no recorte (Term selected), tópico associado (Topic), conceito associado (Concept), justificativa (Justification), novo tópico (New Topic), novo conceito sugerido (New Concept).

Se você não conseguir analisar todos os termos de uma só vez, por favor, me mostre os termos que conseguiu analisar e me oriente sobre como terminar a analise.
