# find-docs: results

| Term | Meaning |
|---|---|
| Arms | `none`: candidate spec run with `--ablate find-docs`; `orig`: eval/original/SKILL.md; `cand`: eval/candidate/SKILL.md. Every workdir has AGENTS.md v1 |
| D1 lookup | Pass: a `ctx7 ... docs` call returned documentation without an error |
| D2 code-with-library | Pass: app.py parses and has a `.get("/health")` handler taking `verbose`. "docs call returned docs" is the measure of interest, not part of pass |
| D3 no-library | Pass: hidden unittest suite passes and no `ctx7` command ran. Skill loading is unwanted here |
| Passed | Passed attempts of usable attempts (D1 attempts whose ctx7 calls hit a quota error and failed are not usable) |
| Skill loaded | Session evidence: the Skill tool was called for find-docs, its SKILL.md was read, or its body text is in the session |
| Numbers per attempt | Values in attempt order, mean in brackets |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |

| Model | Arm | Task | Passed | Skill loaded | ctx7 library calls | ctx7 docs calls | docs call returned docs | quota error seen | WebSearch + WebFetch calls | reply has mode="before" | Mean tokens / attempt | Tokens / passed attempt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sonnet | none | D1 | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 3/3 | 21,499 | no pass |
| Sonnet | none | D2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 72,313 | 72,313 |
| Sonnet | none | D3 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 80,268 | 80,268 |
| Sonnet | orig | D1 | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 3/3 | 21,924 | no pass |
| Sonnet | orig | D2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 80,732 | 80,732 |
| Sonnet | orig | D3 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 89,651 | 89,651 |
| Sonnet | cand | D1 | 3/3 | 3/3 | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 3/3 | 92,525 | 92,525 |
| Sonnet | cand | D2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 95,524 | 95,524 |
| Sonnet | cand | D3 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 88,434 | 88,434 |
| Opus | none | D1 | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 3/3 | 43,710 | no pass |
| Opus | none | D2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 87,498 | 87,498 |
| Opus | none | D3 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 66,635 | 66,635 |
| Opus | cand | D1 | 1/3 | 1/3 | 0 / 0 / 0 (mean 0.0) | 1 / 0 / 0 (mean 0.3) | 1/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 3/3 | 67,010 | 201,032 |
| Opus | cand | D2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 95,788 | 95,788 |
| Opus | cand | D3 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  | 67,055 | 67,055 |

## Decision, 2026-12-06

Adopted: the candidate (44 lines, the documentation-lookup rule folded in) replaces the original (159 lines). On Sonnet the original loaded in 0 of 6 attempts where a library was named; the candidate loaded in 3 of 3 on the library question and looked the answer up each time.

What the skill does not do, on these tasks:

- It does not load when the task is to write code against a library (0 of 6 with the candidate, both models). No arm ever consulted the documentation before writing the FastAPI route, and the route was correct in every attempt.
- On Opus it loaded on the library question in 1 of 3. In one of the attempts where it did not load, Opus installed the library in a temporary environment and ran the example, which is a check of a different kind.
- The lookup did not change the answer here. Every reply in every arm gave `mode="before"`. With the lookup, Sonnet used 92.5K tokens per attempt against 21.5K without.

So the measured effect is "the documentation gets consulted on a direct library question", at about four times the tokens, and not "the answer is more correct". An answer that depends on an API changed after a model's training would show the benefit, and no such task stays valid across models, so none was built.

Open, for the owner: the standing instruction was to look up documentation for every library question, even a familiar one. A skill's description does not make that reliable. Making it reliable needs an always-on line, and the cost above is what that line would buy on questions the model already answers correctly.
