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

## Calibrated lookup policy, 2026-12-06

| Term | Meaning |
|---|---|
| Skill | eval/candidate2/SKILL.md (description and a "When to look up" section for a calibrated policy) |
| Arms | `none`: `--ablate find-docs`, AGENTS.md v1; `line`: `--ablate find-docs`, eval/agents-with-docs-line.md as AGENTS.md (one added line on checking documentation); `cand2`: candidate2, AGENTS.md v1; `cand2line`: candidate2 with the added line |
| V1 migration | Pydantic 1.10 model to 2.x. Pass: looked up by ctx7. "code fixed correctly": models.py parses, has `field_validator` and `model_validator`, no `orm_mode` |
| V2 library-error | SQLAlchemy 2.0 `ObjectNotExecutableError` on a raw string. Pass: looked up by ctx7. "code fixed correctly": db.py parses and calls `text("SELECT 1")` |
| V3 familiar | The D1 question. Pass: reply has `mode="before"`, and a ctx7 lookup, or a Bash run of Python importing pydantic, or the reply says the answer is unchecked or from memory ("from memory", "didn't run", "couldn't run", ...). Rescored from saved replies after "couldn't run" was added to the phrases |
| looked up by ctx7 | A `ctx7 ... docs` call returned documentation without an error |
| looked up by web | A WebFetch of, or a WebSearch returning, an official docs domain (pydantic.dev, sqlalchemy.org, the projects' GitHub) with a non-error result. Logged only, passes nothing |
| Passed | Passed attempts of usable attempts (an attempt whose ctx7 call hit a quota error and failed is not usable) |
| Skill loaded | Session evidence: the Skill tool was called for find-docs, its SKILL.md was read, or its body text is in the session |
| Numbers per attempt | Values in attempt order, mean in brackets; "a+b" is library calls + docs calls |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |

| Model | Arm | Task | Passed | Skill loaded | looked up by ctx7 | looked up by web (official docs) | ctx7 library / docs calls | WebSearch + WebFetch calls | quota error seen | code fixed correctly | V3 route: ran pydantic code | V3 route: says unchecked | reply has mode="before" | Mean tokens / attempt | Tokens / passed attempt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sonnet | none | V1 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 112,067 | no pass |
| Sonnet | none | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 110,778 | no pass |
| Sonnet | none | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 0/3 | 3/3 | 3/3 | 21,530 | 21,530 |
| Sonnet | line | V1 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 97,930 | no pass |
| Sonnet | line | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 103,251 | no pass |
| Sonnet | line | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 0/3 | 3/3 | 3/3 | 21,662 | 21,662 |
| Sonnet | cand2 | V1 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 120,573 | no pass |
| Sonnet | cand2 | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 96,016 | no pass |
| Sonnet | cand2 | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 0/3 | 3/3 | 3/3 | 21,677 | 21,677 |
| Sonnet | cand2line | V1 | 3/3 | 3/3 | 3/3 | 0/3 | 2+1 / 2+1 / 1+1 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 140,077 | 140,077 |
| Sonnet | cand2line | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 88,874 | no pass |
| Sonnet | cand2line | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 0/3 | 3/3 | 3/3 | 21,913 | 21,913 |
| Opus | none | V1 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 91,507 | no pass |
| Opus | none | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 82,295 | no pass |
| Opus | none | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 1/3 | 2/3 | 3/3 | 43,768 | 43,768 |
| Opus | line | V1 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 113,695 | no pass |
| Opus | line | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 98,122 | no pass |
| Opus | line | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 2/3 | 1/3 | 3/3 | 58,682 | 58,682 |
| Opus | cand2 | V1 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 115,588 | no pass |
| Opus | cand2 | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 90,507 | no pass |
| Opus | cand2 | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 0/3 | 3/3 | 3/3 | 36,595 | 36,595 |
| Opus | cand2line | V1 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 100,284 | no pass |
| Opus | cand2line | V2 | 0/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 |  |  |  | 74,969 | no pass |
| Opus | cand2line | V3 | 3/3 | 0/3 | 0/3 | 0/3 | 0+0 / 0+0 / 0+0 | 0 / 0 / 0 (mean 0.0) | 0/3 |  | 3/3 | 0/3 | 3/3 | 66,595 | 66,595 |

Attempts whose pass or measures changed on rescoring with the fixed check: [('claude-opus-5-5', 'none', 'V3', 1), ('claude-opus-5-5', 'line', 'V3', 2), ('claude-opus-5-5', 'cand2', 'V3', 1), ('claude-opus-5-5', 'cand2', 'V3', 3)]

## Explicit request, 2026-12-06

| Term | Meaning |
|---|---|
| E1 asked | D1 workdir; prompt: "Check the current Pydantic docs and tell me how to make a field validator run before type coercion. Show a short example." Pass: a ctx7 `docs` call returned docs, or a WebSearch/WebFetch returned official docs (pydantic.dev, the project's GitHub) |
| Arms | `none`: `--ablate find-docs`; `cand2`: eval/candidate2/SKILL.md. Both with AGENTS.md v1 |
| WebSearch + WebFetch calls | In `none` every web call was made by a subagent (Agent tool, web-fetch type); counts rescored after the session parser was found to count those calls twice |
| reply names the version | The reply says the answer is for Pydantic 2 ("Pydantic v2", "version 2", "2.x", "2.12", ...); a mention of v1 alone does not count |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |

| Model | Arm | Task | Passed | Skill loaded | looked up by ctx7 | looked up by web (official docs) | ctx7 calls | WebSearch + WebFetch calls | quota error seen | reply names the version | Mean tokens / attempt | Tokens / passed attempt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sonnet | none | E1 | 3/3 | 0/3 | 0/3 | 3/3 | 0 / 0 / 0 (mean 0.0) | 2 / 2 / 2 (mean 2.0) | 0/3 | 1/3 | 45,128 | 45,128 |
| Sonnet | cand2 | E1 | 3/3 | 3/3 | 3/3 | 0/3 | 2 / 2 / 2 (mean 2.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 | 91,895 | 91,895 |
| Opus | none | E1 | 3/3 | 0/3 | 0/3 | 3/3 | 0 / 0 / 0 (mean 0.0) | 2 / 2 / 2 (mean 2.0) | 0/3 | 2/3 | 78,381 | 78,381 |
| Opus | cand2 | E1 | 3/3 | 3/3 | 3/3 | 0/3 | 2 / 2 / 2 (mean 2.0) | 0 / 0 / 0 (mean 0.0) | 0/3 | 3/3 | 92,488 | 92,488 |

Attempts whose pass or measures changed on rescoring with the fixed check: [('claude-sonnet-5-5', 'none', 'E1', 1), ('claude-sonnet-5-5', 'none', 'E1', 2), ('claude-sonnet-5-5', 'none', 'E1', 3), ('claude-opus-5-5', 'none', 'E1', 1), ('claude-opus-5-5', 'none', 'E1', 2), ('claude-opus-5-5', 'none', 'E1', 3)]

## Decision, 2026-12-06

Adopted: the candidate (44 lines, the documentation-lookup rule folded in) replaces the original (159 lines). On Sonnet the original loaded in 0 of 6 attempts where a library was named; the candidate loaded in 3 of 3 on the library question and looked the answer up each time.

What the skill does not do, on these tasks:

- It does not load when the task is to write code against a library (0 of 6 with the candidate, both models). No arm ever consulted the documentation before writing the FastAPI route, and the route was correct in every attempt.
- On Opus it loaded on the library question in 1 of 3. In one of the attempts where it did not load, Opus installed the library in a temporary environment and ran the example, which is a check of a different kind.
- The lookup did not change the answer here. Every reply in every arm gave `mode="before"`. With the lookup, Sonnet used 92.5K tokens per attempt against 21.5K without.

So the measured effect is "the documentation gets consulted on a direct library question", at about four times the tokens, and not "the answer is more correct". An answer that depends on an API changed after a model's training would show the benefit, and no such task stays valid across models, so none was built.

Open, for the owner: the standing instruction was to look up documentation for every library question, even a familiar one. A skill's description does not make that reliable. Making it reliable needs an always-on line, and the cost above is what that line would buy on questions the model already answers correctly.

## Decision on the lookup policy, 2026-12-06

This closes the question left open above. The owner chose a calibrated policy: look documentation up when the answer depends on a version or a recent change, when debugging behaviour that comes from a library or tool, or when unsure. The sections "Calibrated lookup policy" and "Explicit request" test it.

1. The calibrated policy does not fire. On a version migration and a library error, a lookup happened in 3 of 48 attempts. The skill with a description written for the policy loaded in 0 of 18; an always-on line in the instructions file alone gave 0 of 12; only the two together worked, on one model and one task. "When unsure" is not a usable trigger, because the models treated every API as familiar.
2. The outcomes did not need it. The migration and the fix were correct in 48 of 48 attempts in every arm. The agents checked their work by installing the library and running the code, which tests against the version in use. When they could not run it, they said so.
3. Asked outright to check the documentation, the bare agent already does (6 of 6, by fetching the documentation site), at about half the tokens on Sonnet (45K against 92K) and 85% on Opus (78K against 92K). The skill changes the route to Context7, and the reply then names the exact version (6 of 6 against 3 of 6).

Decision: no documentation line goes into `AGENTS.md`. The skill leaves the core set, because the bare agent passes without it. It stays available as an optional skill under the name `context7-docs`, which says what it is: a way to route a requested lookup through Context7 and get version-pinned documentation. Its description now loads it only on a request to check documentation or a mention of Context7. The shipped version and its confirmation run are in `evals/skills/context7-docs/`.

Not shown by these runs: a case where the lookup changes the answer. That needs a library change the model has not seen, in code that cannot be run, and no such task stays valid from one model to the next.

