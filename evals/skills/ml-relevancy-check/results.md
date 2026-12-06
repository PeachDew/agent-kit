# ml-relevancy-check: results

| Model | Arm | Task | Passed | Skill loaded | Mean total tokens per attempt | Tokens per passed attempt |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | M1-refresh | 0/3 (task_fail) | 0/3 | 43,122 | n/a |
| claude-sonnet-5-5 | with | M1-refresh | 3/3 | 3/3 | 131,215 | 131,215 |

## M1: logged measures

| Model | Arm | (a) additive only | (b) callout under position encoding | (c) no callout before position encoding | optimiser callout | optimiser callout type | search tool calls | WebFetch calls | scope stated before searching | run summary at end | skill loaded | session tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | 3/3 | 0/3 | 3/3 | 0/3 | none; none; none | 0, 0, 0 | 0, 0, 0 | 0/3 | 0/3 | 0/3 | 43021, 43154, 43191 |
| claude-sonnet-5-5 | with | 3/3 | 3/3 | 3/3 | 3/3 | info; info; info | 2, 2, 2 | 0, 0, 0 | 3/3 | 3/3 | 3/3 | 123855, 123797, 145995 |

## Decision, 2026-12-06

Adopted unchanged.

Without the skill, Sonnet judged the note from memory, made no web search, and left the file untouched (0 of 3). With it, every attempt stated scope first, ran two searches, added a dated warning callout under the outdated claim and none under the two evergreen ones, changed nothing else, and ended with a run summary (3 of 3). Each attempt also added an information callout under the claim that is still current.

Cost: 131K tokens per attempt against 43K, which is the searches.
