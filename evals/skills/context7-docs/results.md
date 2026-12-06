# context7-docs: results

This skill was measured under its earlier name, `find-docs`. The full record, including why it left the core set, is in `evals/skills/find-docs/results.md`. This file covers only the version that ships.

## Confirmation run, 2026-12-06

The shipped skill differs from the last measured candidate in its name, its description (it loads on a request to check documentation or a mention of Context7), and a shorter introduction. One task checks that it still loads and still routes the lookup through Context7: "Check the current Pydantic docs and tell me how to make a field validator run before type coercion. Show a short example." `AGENTS.md` v1 present, 3 attempts.

| Model | Passed | Skill loaded | Looked up through Context7 | Context7 calls per attempt | Web calls |
|---|---|---|---|---|---|
| claude-sonnet-5-5 | 3/3 | 3/3 | 3/3 | 2 | 0 |

Per-attempt measures are in `metrics.jsonl`. The checks are the `find-docs` ones (`evals/skills/find-docs/eval/checks.py`), run with `EVAL_SKILL=context7-docs`.

Without the skill, the same request was answered by fetching the documentation site in 6 of 6 attempts, at about half the tokens on Sonnet. The skill is therefore optional: it is for wanting Context7 specifically, or documentation pinned to one version.
