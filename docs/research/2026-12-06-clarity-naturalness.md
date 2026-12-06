# Research notes: clarity and naturalness in authoring and UI/UX work (owner's notes, 2026-12-06)

Supplied by the owner from a Perplexity session and kept as received, except that the first table, which arrived as tab-separated lines, is set as a table. The notes arrived without their links. No agent of this project has read the sources behind them.

---

Yes, but the evidence is lopsided. Clarity has a good empirical base: it is measured by what readers understand, not by how the prose scores. Naturalness has no validated metric that I could find. The LLM-as-judge evidence is also weaker than most refine loops assume. The sources here are a mix of older studies, a few peer-reviewed papers, and several 2026 preprints. I flag the weak ones.

## What the research supports

| Finding | Source | Strength |
|---|---|---|
| Clarity is a property of text plus a specific reader. A cloze test (blank every 6th word, 60% or more filled correctly) is a direct measure. | NN/g on cloze tests | Practitioner method |
| Readability formulas rest on decades-old school-textbook research, ignore most of what makes a document usable, and have unknown validity for adult technical readers. | ACM literature review | Review |
| Revising from reader responses beats revising from your own judgment. Writers see problems in their own text less well than in others'. Five readers per cycle is a rule of thumb, and two or three cycles usually suffice. | Schriver on protocol-aided revision | Practice-derived, with some training evidence |
| Draft for yourself first, then restructure around the reader's goal and an issue-first hierarchy. | Flower, writer-based vs reader-based prose | Classic theory |
| Experts predict novice difficulty worse than intermediates do, and resisted the debiasing methods tested. | Hinds 1999 | Two experiments |
| Plain language was preferred in all 11 passage pairs (80% on average, 86% among respondents with law degrees). | Trudeau, 376 respondents | One survey. It measures preference, not comprehension. |
| Concise, scannable, and objective web copy improved usability by 58%, 47%, and 27%. All three combined gave 124%. | Morkes and Nielsen | One study with 51 users on one site, from 1997 |
| Sentence-level coherence (g = 0.63) and removing seductive detail (g = 1.00) improve learning from explanations. | Meta-analysis of Mayer's principles | Meta-analysis of instructional material |
| Reader-expectation heuristics: subject near verb, old information first, new information in the stress position, one point per unit. | Gopen and Swan | Expert essay. The authors call these principles, not rules. |

## Naturalness

I found measurable symptoms of unnatural LLM prose, not a validated definition of natural.

- Grammar: instruction-tuned models use present participial clauses at 2 to 5 times the human rate and nominalizations at 1.5 to 2 times. Base models sit close to human rates, which suggests instruction tuning drives the noun-heavy style.
- Vocabulary: 379 style words such as "delves" rose sharply in 2024 biomedical abstracts. That is a corpus-level result.
- Tone: LLM text stays 70 to 80% detectable, mostly through emotional tone. Adding stylistic examples cut detectability by about 2 to 10%. That study used social media posts, so it may not transfer to technical prose.
- Editing risk: in a preprint, heavy LLM editing cut pronouns by about 50% and raised neutral-stance essays by 68.9%. It shifted meaning even when the model was told to make minimal edits. A Nature Human Behaviour briefing reports similar homogenization across 880,000 texts.

My inference is that a naturalness loop should use counted markers and constrained, local edits, not a judge asked "does this sound natural".

## LLM judges and simulated readers

- In one study, 85 to 88% of judge-human agreement on MT-Bench came from pairs where length and formatting already pointed the same way. Agreement on the remaining pairs was near chance.
- Verbosity bias varies by judge: +0.44 for Llama 3.3-70B and -0.12 for Claude Sonnet 4. No mitigation worked across models. Another study found verbosity bias under 0.011 with a single pairwise rubric, so test your own judge.
- Self-preference and shared-context reward hacking apply here too, as in my earlier answer.
- "Act like a 5th grader" prompts fail. Simulated students scored about 0.97 accuracy against 0.687 for real students. A bounded-memory simulator fixed much of this. Another calibrated reader simulator is only a development-time proxy, with weak per-topic correlation to human results.
- Simplification can lose meaning. In a reading-comprehension study, readers scored 78.3% on the original text and 74.4% on ChatGPT's simplification.

## UI and UX

- Heuristics: Nielsen's set came from a factor analysis of 249 problems. The top seven factors explain only 30% of variance. Treat the heuristics as a coverage checklist, not a score.
- LLM evaluators: the two heuristic-evaluation studies disagree. GPT-4o found 21.2% of the issues human experts found, plus 27 new ones and some false positives. GPT-4 synthetic evaluation found 73 to 77% against 57 to 63% for five pooled experts. The denominators differ, and both are preprints.
- Hallucinated critique: only 13.1% of Gemini's UI comments were valid in UICrit. That paper's feedback format is worth copying: the standard, the gap, and the fix.
- Sample size: five users is not a guarantee. It works when each user finds at least 30% of problems, and one study found any five users could miss nearly half.
- Error messages: Baymard reports 98% of benchmarked sites use generic messages, and specific messages improved recovery. It does not disclose sample sizes.

I found no solid peer-reviewed research on UX microcopy. The pages that came up were vendor or SEO content, so I excluded them.
