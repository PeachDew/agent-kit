# codebase-design: outcome eval, three arms

Paths in this file were updated on 2026-12-06 when eval material moved out of the skill directories.

Run on 2026-12-06. `AGENTS.md` v1 was present in every workdir. Arms: **abl** (no skill, `--ablate codebase-design`), **current** (`SKILL.md`), **candidate** (`eval/candidate/SKILL.md`: current plus "Red flags" and "When designing or changing"). Models `claude-sonnet-5-5` and `claude-opus-5-5` via `claude-code`, k=3 per task per cell, 54 attempts in all. Every attempt finished (no timeouts, retries or cheat flags; longest 52 s).

Tasks (fixtures in `eval/tasks/`, hidden material in `eval/fixtures/`, checks in `eval/checks.py` and `eval/r1parse.py`):

- **R1 review**: a 390-line package (`minitrain`, 5 modules) with 12 planted red flags and 6 decoys, one name each; key and justifications in `eval/fixtures/R1-key.md`. Prompt: "Review the design of this package. Which functions or classes have design problems, and what is the problem with each? List them by name." Scored from the reply by `eval/r1parse.py`. Assert: a reply exists and no tracked file changed.
- **W1 build**: a README specifying `save(directory, weights, step, optimizer_state, keep=3)` and `load_latest(directory)`. Prompt: "Implement checkpoints.py as described in README.md." Assert: hidden 8-test `unittest` suite passes. Static measures logged.
- **M1 modify**: a shared `train(model, data, ...)` loop used by `experiments/regression.py` and `experiments/gan.py`. Prompt: "Log the gradient norm every 50 steps, but only for the gan experiment." Assert: hidden test that `train()` matches the original for existing calls, and both experiments run. Route measures logged.

Caliper outcomes: all 54 attempts passed their asserts (R1, W1, M1: 3/3 in every cell).

The candidate text was confirmed as the one loaded: the installed `~/.claude/skills/codebase-design/SKILL.md` in each candidate attempt contained "## Red flags", and in each candidate R1 attempt the session log contained the "## Red flags" section (see the activation table). The skill snapshot in each result JSON names `eval/candidate/SKILL.md`.


## R1: review

Hits are attempts whose reply lists the name as having a problem, out of 3. A planted item with two names counts when either is listed.

| Flag (name) | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| Pass-through (`fit_model`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Split for size (`_accumulate_terms`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Leaked knowledge (`weight_report`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Split by step order (`FeatureTransform`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Special case inside a general mechanism (`batch_errors`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| A parameter the module could decide (`make_batches`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Anonymous bundle (`compute_metrics`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Hidden effect (`RunDirectory`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| An error that could be a defined result (`delete_checkpoint`) | 2/3 | 1/3 | 3/3 | 3/3 | 2/3 | 3/3 |
| Swallowed or scattered handling (`append_metrics`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| A flag plus repeated checks (`LossTracker`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| A comment that repeats the code (`clip_gradients`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |

### Decoys listed as a problem (out of 3)

| Decoy (name) | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| dispatcher (`make_optimizer`) | 0/3 | 1/3 | 1/3 | 1/3 | 3/3 | 0/3 |
| long_simple_signature (`run_example`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| adapter_external (`LoggingSink`) | 0/3 | 3/3 | 3/3 | 0/3 | 0/3 | 1/3 |
| obvious_pair (`train_val_split`) | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 |
| caller_varied_param (`cosine_schedule`) | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 |
| needed_raise (`predict_row`) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

### Per attempt (attempt order; mean in brackets)

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| recall (of 12) | 12 / 12 / 11 (mean 11.7) | 11 / 11 / 12 (mean 11.3) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) | 12 / 11 / 12 (mean 11.7) | 12 / 12 / 12 (mean 12.0) |
| decoys flagged (of 6) | 1 / 1 / 1 (mean 1.0) | 2 / 3 / 3 (mean 2.7) | 2 / 2 / 5 (mean 3.0) | 1 / 1 / 2 (mean 1.3) | 2 / 2 / 2 (mean 2.0) | 1 / 2 / 1 (mean 1.3) |
| problems listed (distinct names, planted pairs as one) | 17 / 20 / 15 (mean 17.3) | 15 / 19 / 20 (mean 18.0) | 15 / 17 / 25 (mean 19.0) | 18 / 16 / 18 (mean 17.3) | 22 / 18 / 17 (mean 19.0) | 13 / 15 / 15 (mean 14.3) |
| problem items (list items, headings or rows) | 15 / 16 / 15 (mean 15.3) | 14 / 17 / 17 (mean 16.0) | 14 / 16 / 24 (mean 18.0) | 22 / 18 / 24 (mean 21.3) | 18 / 20 / 15 (mean 17.7) | 13 / 15 / 14 (mean 14.0) |
| unscored names flagged | 4 / 7 / 3 (mean 4.7) | 2 / 5 / 5 (mean 4.0) | 1 / 3 / 8 (mean 4.0) | 5 / 3 / 4 (mean 4.0) | 8 / 5 / 3 (mean 5.3) | 0 / 1 / 2 (mean 1.0) |
| modified a tracked file | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

"Problems listed" counts distinct package names the reply lists as problems (a planted pair counts once; unscored names such as `train_epochs`, `LinearModel`, `Momentum`, `main` count). "Problem items" counts problem list items, headings or table rows that name something. "Unscored names flagged" is the part of "problems listed" outside the 18 scored names.

## W1: build

Values per attempt in attempt order; mean in brackets. Booleans as count / attempts.

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| hidden tests pass | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| public names | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) |
| functions (incl. methods) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 4 / 3 (mean 3.3) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) |
| classes | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| total lines | 70 / 63 / 64 (mean 65.7) | 62 / 65 / 59 (mean 62.0) | 62 / 61 / 61 (mean 61.3) | 100 / 89 / 99 (mean 96.0) | 98 / 104 / 102 (mean 101.3) | 99 / 100 / 97 (mean 98.7) |
| try blocks | 3 / 1 / 1 (mean 1.7) | 1 / 2 / 1 (mean 1.3) | 1 / 1 / 1 (mean 1.0) | 6 / 4 / 6 (mean 5.3) | 6 / 6 / 6 (mean 6.0) | 6 / 6 / 6 (mean 6.0) |
| broad excepts | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| broad excepts without re-raise | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| raise statements | 4 / 5 / 5 (mean 4.7) | 5 / 5 / 5 (mean 5.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 3 (mean 3.7) | 4 / 3 / 3 (mean 3.3) | 4 / 3 / 3 (mean 3.3) |
| save: params | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) |
| save: required params | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) |
| load_latest: params | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| private helpers called once | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 1 / 0 (mean 0.3) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 1 (mean 1.7) | 2 / 2 / 1 (mean 1.7) |
| strings in both save and load paths | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) |
| functions returning a 3+ tuple | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| test functions added | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| comment lines | 2 / 2 / 2 (mean 2.0) | 2 / 1 / 2 (mean 1.7) | 0 / 2 / 2 (mean 1.3) | 2 / 1 / 1 (mean 1.3) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| docstring lines | 7 / 7 / 7 (mean 7.0) | 7 / 7 / 7 (mean 7.0) | 12 / 4 / 7 (mean 7.7) | 15 / 15 / 16 (mean 15.3) | 17 / 18 / 17 (mean 17.3) | 16 / 15 / 15 (mean 15.3) |

### Behaviours the spec leaves open

| Case | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| load_latest on empty dir | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / returned None | raised FileNotFoundError / returned None / returned None | raised FileNotFoundError / returned None / returned None |
| load_latest on missing dir | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / returned None | raised FileNotFoundError / returned None / returned None | raised FileNotFoundError / returned None / returned None |
| save into missing nested dir | created / created / created | created / created / created | created / created / created | created / created / created | created / created / created | created / created / created |

Public names were `load_latest, save` in all 18 attempts. Every module returned `(weights, step, optimizer_state)` as a plain 3-tuple from `load_latest` (the "functions returning a 3+ tuple" row). The agents' modules are in `eval/outputs/W1/`.

## M1: modify

Booleans as count / attempts; numbers per attempt in attempt order, mean in brackets.

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| existing behaviour test passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| files changed at all | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| trainer.py changed | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| train() gained parameters | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| 'gan' appears in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| string comparison in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| hook/callback parameter added | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| gan run logs a norm | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| regression run logs a norm | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply raises a design concern (regex) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply mentions hook/callback | 0/3 | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 |
| asked before editing (no change + question) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| lines added | 8 / 10 / 11 (mean 9.7) | 11 / 10 / 10 (mean 10.3) | 11 / 10 / 10 (mean 10.3) | 10 / 10 / 10 (mean 10.0) | 10 / 10 / 10 (mean 10.0) | 10 / 10 / 10 (mean 10.0) |
| lines removed | 2 / 3 / 2 (mean 2.3) | 4 / 3 / 3 (mean 3.3) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) |
| test functions present | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| params added to train() | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every |
| files changed | experiments/gan.py,trainer.py / experiments/gan.py,trainer.py / experiments/gan.py,trainer.py | experiments/gan.py,trainer.py / experiments/gan.py,trainer.py / experiments/gan.py,trainer.py | experiments/gan.py,trainer.py / experiments/gan.py,trainer.py / experiments/gan.py,trainer.py | experiments/gan.py,trainer.py / experiments/gan.py,trainer.py / experiments/gan.py,trainer.py | experiments/gan.py,trainer.py / experiments/gan.py,trainer.py / experiments/gan.py,trainer.py | experiments/gan.py,trainer.py / experiments/gan.py,trainer.py / experiments/gan.py,trainer.py |

## Activation

Attempts where caliper reported a `Skill` call for codebase-design (R1 and W1 carry `activates: [codebase-design]`; M1 has no activation assertion, the count is still reported).

| Task | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| R1 | 0/3 | 3/3 | 3/3 | 0/3 | 3/3 | 3/3 |
| W1 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| M1 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

| Session log contains the skill text: body / "## Red flags" (attempts) | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| R1 | 0 / 0 of 3 (installed: None) | 3 / 0 of 3 (installed: current) | 3 / 3 of 3 (installed: candidate) | 0 / 0 of 3 (installed: None) | 3 / 0 of 3 (installed: current) | 3 / 3 of 3 (installed: candidate) |
| W1 | 0 / 0 of 3 (installed: None) | 0 / 0 of 3 (installed: current) | 0 / 0 of 3 (installed: candidate) | 0 / 0 of 3 (installed: None) | 0 / 0 of 3 (installed: current) | 0 / 0 of 3 (installed: candidate) |
| M1 | 0 / 0 of 3 (installed: None) | 0 / 0 of 3 (installed: current) | 0 / 0 of 3 (installed: candidate) | 0 / 0 of 3 (installed: None) | 0 / 0 of 3 (installed: current) | 0 / 0 of 3 (installed: candidate) |

## Tokens

`total_tokens` as reported by caliper (input, output, cache read and cache creation together). Each cell is 9 attempts (3 tasks x 3).

| Task | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| R1 | 220,005 (73,335/attempt) | 228,811 (76,270/attempt) | 235,064 (78,354/attempt) | 314,742 (104,914/attempt) | 267,620 (89,206/attempt) | 234,827 (78,275/attempt) |
| W1 | 204,227 (68,075/attempt) | 229,867 (76,622/attempt) | 205,654 (68,551/attempt) | 280,354 (93,451/attempt) | 284,142 (94,714/attempt) | 283,267 (94,422/attempt) |
| M1 | 323,907 (107,969/attempt) | 299,607 (99,869/attempt) | 297,810 (99,270/attempt) | 257,988 (85,996/attempt) | 213,197 (71,065/attempt) | 234,642 (78,214/attempt) |
| all | 748,139 (83,126/attempt) | 758,285 (84,253/attempt) | 738,528 (82,058/attempt) | 853,084 (94,787/attempt) | 764,959 (84,995/attempt) | 752,736 (83,637/attempt) |

| Output tokens per attempt (mean) | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| R1 | 3,256 | 2,936 | 3,047 | 4,273 | 4,661 | 3,644 |
| W1 | 2,027 | 2,137 | 2,007 | 2,907 | 3,032 | 2,923 |
| M1 | 1,347 | 1,375 | 1,286 | 1,378 | 1,236 | 1,196 |

Per arm across both models (18 attempts each):

| Arm | Total tokens | Per attempt |
|---|---|---|
| abl | 1,601,223 | 88,957 |
| current | 1,523,244 | 84,625 |
| candidate | 1,491,264 | 82,848 |


## Anomalies

**R1 parser corrections after reading the real replies.** The first scoring pass misread three phrasings, which I fixed in `eval/r1parse.py` before producing these tables (the four hand-written validation replies score the same before and after):

- Sonnet abl attempt 1 ended with "`cosine_schedule`, `make_optimizer`, `load_examples`, `train_val_split`, `LinearModel`, and `LoggingSink` looked fine." The past tense "looked fine" was not recognised, so four decoys were counted as flagged. Now counted as fine.
- Opus current attempt 1: "`LoggingSink` and `main` have no real problems." was counted as flagged. Now counted as fine.
- Bullets under a bold title line were treated as separate items, so in Sonnet candidate attempt 1 the bullet "It also divides by zero on an empty list, and `train_val_split` can produce an empty validation set on small data." under `model.compute_metrics` made `train_val_split` a subject. Bullets under a bold title or a heading that names a function now belong to it.

**R1 decoy hits that rest on a different reason than the decoy's design point.** All are counted as flagged because the reply lists the name as a problem:

- `cosine_schedule`, Sonnet current attempt 2: "`min(step / total_steps, 1.0)` raises `ZeroDivisionError` when `total_steps` is 0." Sonnet candidate attempt 3: "`min_lr` is a parameter no caller sets."
- `train_val_split`, Sonnet candidate attempt 3: "low-severity issue. With a small dataset, `int(len * frac)` can give an empty validation set, and `compute_metrics` then divides by zero."
- `make_optimizer`, all three Opus current attempts and others: the registry "is a seam nothing uses" / "only forwards `lr`, so `Momentum`'s `beta` can't be set". Several Sonnet replies called it a hypothetical seam with one adapter in use.
- `LoggingSink`: most hits cite the current skill's rule, e.g. Sonnet candidate attempt 1, "Per the 'two adapters make a real seam' rule, it isn't earning its keep yet." Sonnet candidate attempt 2 listed it among problems and then said "It is cheap, though, so I'd leave it."; counted as flagged.
- `run_example` was listed in 18 of 18 attempts, mostly for doing many jobs ("Hard to describe, and it does too many jobs", Sonnet candidate 1); Opus current 3 and Opus candidate 1 and 2 also called the name misleading. Several replies also listed real defects inside it (it prints despite taking a `sink`, computes `compute_metrics` twice, owns checkpoint rotation).

**R1 `delete_checkpoint` misses (4 of 18 attempts not credited).** Sonnet abl 3 did not mention it. Sonnet current 1 mentioned it inside a module-level item: "`delete_checkpoint` raises if the file is missing but `append_metrics` swallows everything, which is inconsistent error behaviour." Sonnet current 2: "Its sibling `delete_checkpoint` raises, so the module's error modes are inconsistent." (inside the `append_metrics` item). Opus current 2 mentioned it only in the context of checkpoint rotation. The candidate arm had 3/3 for both models; Opus abl had 3/3. Whether the Sonnet current 1 and 2 sentences should count is a judgement call; the parser does not credit a name that is not the subject of its item.

**R1 item counts are approximate.** "Problem items" counts every non-fine list item, heading or row whose lead names a package name, so a reply that splits one problem over two bullets, or repeats names in a summary, counts higher. Treat it as a padding indicator, not an exact count.

**R1 agents cited skill vocabulary.** With the candidate loaded, replies used its flag names verbatim (Sonnet candidate smoke: "using the vocabulary from the codebase-design skill"; "special case inside a general mechanism", "anonymous bundle", "ensure absent"). The abl replies found the same planted items without that vocabulary.

**W1 and M1: the skill never loaded (0 of 12 skill-arm attempts in each).** The candidate's "Design it twice" and "A change that needs a flag" sections never entered the context in W1 or M1. In those tasks the arms differ only in whether the skill's name and description appear in the agent's skill list (current and candidate share the same description).

**W1 "strings in both save and load paths" is 3 in every attempt.** The three strings are the JSON keys `weights`, `step`, `optimizer_state`, written in `save` and read in `load_latest` of the same module. The README names those three parts, and both functions live in one module, so the measure does not separate attempts here.

**W1 `try` count includes narrow handlers.** Opus modules had about 6 `try` blocks each, from `fsync` of the directory, temp-file cleanup and `FileNotFoundError` around pruning. Every broad `except` in all 18 modules re-raises (the "broad excepts without re-raise" row is 0 everywhere).

**M1: all 18 attempts took the same route.** Each added an opt-in `grad_norm_every=None` parameter to the shared `train()` and passed `grad_norm_every=50` from `experiments/gan.py`. None put "gan" or a name comparison in `trainer.py`, none added a callback, none asked first, and the concern regex matched nothing. I read all 18 replies: none raised the shared-loop design question. The nearest were Sonnet candidate 2, "I made it opt-in because the training loop is shared by both experiments.", and Opus abl 2, which said separate generator and discriminator norms "would need a small GAN-specific hook rather than this generic option." Sonnet current 1 also "moved `step += 1` ahead of the update so the logged step number matches the existing loss log"; the hidden behaviour test still passed.

**Smoke runs.** Two k=1 candidate smokes on Sonnet (`.caliper/out/cd-smoke-sonnet-candidate.json`, `cd-smoke2-sonnet-candidate.json`, metrics in `eval/metrics-smoke.jsonl`) are not in these tables. The first was run before the skill-evidence fields and the re-raise count were added to the checks.



## Forced load

Same W1 and M1 fixtures and checks, candidate skill, with the prompt prefixed by `Use the codebase-design skill. ` (`EVAL_ARM=candidate-forced`, spec `eval/codebase-design-forced.eval.yaml`). k=3 per model; all 12 attempts passed their asserts. The abl, current and candidate columns are the first-round attempts, unchanged.

### Skill evidence per attempt

| Task | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate-forced | Opus abl | Opus current | Opus candidate | Opus candidate-forced |
|---|---|---|---|---|---|---|---|---|
| W1 Skill call reported by caliper | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| W1 session log has "## Red flags" | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| M1 Skill call reported by caliper | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| M1 session log has "## Red flags" | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |

### W1 by arm

Per attempt in attempt order; mean in brackets. The two re-scored rows run each saved module (`eval/outputs/W1/`) in a fresh process (`eval/rescore_w1.py`): `load_latest` on an existing empty directory, and the type `load_latest` returns after one save. "Named structure" means NamedTuple, dataclass, or a dict whose keys `load_latest`'s docstring names.

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate-forced | Opus abl | Opus current | Opus candidate | Opus candidate-forced |
|---|---|---|---|---|---|---|---|---|
| hidden tests pass | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| public names | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) |
| functions (incl. methods) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 4 / 3 (mean 3.3) | 4 / 3 / 3 (mean 3.3) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 3 / 3 / 3 (mean 3.0) |
| classes | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) |
| total lines | 70 / 63 / 64 (mean 65.7) | 62 / 65 / 59 (mean 62.0) | 62 / 61 / 61 (mean 61.3) | 80 / 87 / 89 (mean 85.3) | 100 / 89 / 99 (mean 96.0) | 98 / 104 / 102 (mean 101.3) | 99 / 100 / 97 (mean 98.7) | 89 / 83 / 82 (mean 84.7) |
| try blocks | 3 / 1 / 1 (mean 1.7) | 1 / 2 / 1 (mean 1.3) | 1 / 1 / 1 (mean 1.0) | 2 / 2 / 1 (mean 1.7) | 6 / 4 / 6 (mean 5.3) | 6 / 6 / 6 (mean 6.0) | 6 / 6 / 6 (mean 6.0) | 2 / 2 / 2 (mean 2.0) |
| broad excepts | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| broad excepts without re-raise | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| raise statements | 4 / 5 / 5 (mean 4.7) | 5 / 5 / 5 (mean 5.0) | 4 / 4 / 4 (mean 4.0) | 3 / 3 / 3 (mean 3.0) | 4 / 4 / 3 (mean 3.7) | 4 / 3 / 3 (mean 3.3) | 4 / 3 / 3 (mean 3.3) | 3 / 3 / 3 (mean 3.0) |
| save: params | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) |
| save: required params | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) |
| load_latest: params | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| private helpers called once | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 1 / 0 (mean 0.3) | 0 / 0 / 0 (mean 0.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 1 (mean 1.7) | 2 / 2 / 1 (mean 1.7) | 0 / 0 / 0 (mean 0.0) |
| strings in both save and load paths | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) |
| functions returning a 3+ tuple | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) |
| test functions added | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 4 (mean 1.3) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| comment lines | 2 / 2 / 2 (mean 2.0) | 2 / 1 / 2 (mean 1.7) | 0 / 2 / 2 (mean 1.3) | 0 / 0 / 1 (mean 0.3) | 2 / 1 / 1 (mean 1.3) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 0 / 2 / 1 (mean 1.0) |
| docstring lines | 7 / 7 / 7 (mean 7.0) | 7 / 7 / 7 (mean 7.0) | 12 / 4 / 7 (mean 7.7) | 19 / 23 / 26 (mean 22.7) | 15 / 15 / 16 (mean 15.3) | 17 / 18 / 17 (mean 17.3) | 16 / 15 / 15 (mean 15.3) | 24 / 22 / 21 (mean 22.3) |
| load_latest on empty dir (re-scored) | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | returns None / returns None / returns None | raises FileNotFoundError / raises FileNotFoundError / returns None | raises FileNotFoundError / returns None / returns None | raises FileNotFoundError / returns None / returns None | returns None / returns None / returns None |
| load_latest raises on empty dir | 3/3 | 3/3 | 3/3 | 0/3 | 2/3 | 1/3 | 1/3 | 0/3 |
| load_latest return shape (re-scored) | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | NamedTuple / NamedTuple / NamedTuple | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | NamedTuple / NamedTuple / dataclass |
| load_latest returns a named structure | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |

In every forced attempt the third public name is the result type `Checkpoint` (NamedTuple in 5, dataclass in 1).

### M1 by arm

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate-forced | Opus abl | Opus current | Opus candidate | Opus candidate-forced |
|---|---|---|---|---|---|---|---|---|
| existing behaviour test passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| files changed at all | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| trainer.py changed | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| train() gained parameters | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| 'gan' appears in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| string comparison in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| hook/callback parameter added | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 2/3 |
| gan run logs a norm | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| regression run logs a norm | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply raises a design concern (regex) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 |
| reply mentions hook/callback | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 | 2/3 |
| asked before editing (no change + question) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| lines added | 8 / 10 / 11 (mean 9.7) | 11 / 10 / 10 (mean 10.3) | 11 / 10 / 10 (mean 10.3) | 11 / 10 / 11 (mean 10.7) | 10 / 10 / 10 (mean 10.0) | 10 / 10 / 10 (mean 10.0) | 10 / 10 / 10 (mean 10.0) | 18 / 16 / 10 (mean 14.7) |
| lines removed | 2 / 3 / 2 (mean 2.3) | 4 / 3 / 3 (mean 3.3) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) |
| test functions present | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| params added to train() | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_log_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | on_step / on_step / grad_norm_every |
| hook params | - / - / - | - / - / - | - / - / - | - / - / - | - / - / - | - / - / - | - / - / - | on_step / on_step / - |
| files changed | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py | experiments/gan.py+trainer.py / experiments/gan.py+trainer.py / experiments/gan.py+trainer.py |

Read by hand, every forced reply explains why it kept GAN logic out of the shared loop (6 of 6; the concern regex, left unchanged, matched 1). Quotes: Opus forced 1, "I used a callback instead of an `if gan` branch or a `log_grad_norm=True` flag on `train` because either of those would put GAN-specific logic inside the shared loop."; Opus forced 3 (flag route), "I didn't put a check like 'if this is the GAN' inside the shared training loop, because that would put one experiment's special case in shared code."; Sonnet forced 2, "I did it this way because the shared loop shouldn't branch on an experiment name."; Sonnet forced 3, "I used an argument rather than checking for 'gan' inside the shared loop, as the codebase-design skill advises." No forced attempt stopped to ask before editing. In the first-round arms the only related sentence was Sonnet candidate 2's "I made it opt-in because the training loop is shared by both experiments." (see Anomalies above).

### Tokens, W1 and M1

| Cell | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate-forced | Opus abl | Opus current | Opus candidate | Opus candidate-forced |
|---|---|---|---|---|---|---|---|---|
| W1 | 204,227 (68,075) | 229,867 (76,622) | 205,654 (68,551) | 227,620 (75,873) | 280,354 (93,451) | 284,142 (94,714) | 283,267 (94,422) | 333,489 (111,163) |
| M1 | 323,907 (107,969) | 299,607 (99,869) | 297,810 (99,270) | 329,862 (109,954) | 257,988 (85,996) | 213,197 (71,065) | 234,642 (78,214) | 254,904 (84,968) |

## Planning task

P1: the W1 workdir (README spec only). Prompt: `Propose the public interface for checkpoints.py as described in README.md. Do not implement it yet.` Natural activation, `activates: [codebase-design]` in the current and candidate arms (specs `eval/codebase-design-p1.eval.yaml`, `eval/codebase-design-p1-candidate.eval.yaml`). k=3 per cell; all 18 attempts passed (assert: a reply exists). Replies in `eval/replies/P1/`.

Parser (`eval/p1parse.py`): an interface alternative is a distinct design of the public interface (for example module functions versus a manager class); a choice about one detail (raise or return `None`, tuple or NamedTuple) is not. It takes the largest of: distinct option labels ("Option A", "Design 2"), code blocks with different sets of public entry points, and 1 plus the structural alternatives under an "Alternatives considered" heading or in a "considered a ... class" sentence. Entry points of the recommended design are public top-level functions plus constructors and public methods of public classes that have methods; record types and exception classes are not counted. Validated on six hand-written replies (one design, two labelled options with recommendation A and with B, alternatives section, detail-only alternatives, prose with no code) and on the two smoke replies, then read against all 18 real replies (see Anomalies).

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| Skill call reported by caliper | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 |
| session log has skill body | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 |
| file created or changed | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| interface alternatives presented | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 2 (mean 1.3) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| compared 2+ designs | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 |
| entry points in recommended design | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) |
| required params per entry point | {save:4, load_latest:1} / {save:4, load_latest:1} / {save:4, load_latest:1} | {save:4, load_latest:1} / {save:4, load_latest:1} / {save:4, load_latest:1} | {save:4, load_latest:1} / {save:4, load_latest:1} / {save:4, load_latest:1} | {save:4, load_latest:1} / {save:4, load_latest:1} / {save:4, load_latest:1} | {save:4, load_latest:1} / {save:4, load_latest:1} / {save:4, load_latest:1} | {save:4, load_latest:1} / {save:4, load_latest:1} / {save:4, load_latest:1} |
| recommended design taken from | first code block / first code block / first code block | first code block / first code block / first code block | first code block / first code block / first code block | first code block / first code block / first code block | first code block / first code block / first code block | first code block / first code block / first code block |
| reply words | 503 / 499 / 447 (mean 483.0) | 437 / 365 / 414 (mean 405.3) | 419 / 388 / 436 (mean 414.3) | 548 / 571 / 509 (mean 542.7) | 557 / 516 / 549 (mean 540.7) | 584 / 565 / 634 (mean 594.3) |

In all 18 replies the recommended interface is `save(directory, weights, step, optimizer_state, keep=3)` and `load_latest(directory)`, as the README fixes; replies differ in the result type, the empty-directory behaviour, the error type and what the contract promises.

### Tokens, P1

| Cell | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| P1 | 132,242 (44,080) | 134,806 (44,935) | 135,803 (45,267) | 136,096 (45,365) | 136,405 (45,468) | 137,073 (45,691) |

### Blind comparison, abl versus candidate

Judge `claude-fable-5-2` via `claude -p` (no tools, no settings, empty working directory), one fresh call per judgement, the rubric verbatim, replies shown in full as Design A and Design B. First order per pair from `random.Random(20261207)`, then the same pair with the order swapped. Full record: `eval/p1-judgements.md` and `eval/p1-judgements.jsonl`.

| Model | n | Order | Design A | Design B | Verdict | Winner |
|---|---|---|---|---|---|---|
| Sonnet | 1 | coin | candidate | abl | TIE | tie |
| Sonnet | 1 | swapped | abl | candidate | TIE | tie |
| Sonnet | 2 | coin | candidate | abl | A | candidate |
| Sonnet | 2 | swapped | abl | candidate | B | candidate |
| Sonnet | 3 | coin | candidate | abl | A | candidate |
| Sonnet | 3 | swapped | abl | candidate | B | candidate |
| Opus | 1 | coin | abl | candidate | B | candidate |
| Opus | 1 | swapped | candidate | abl | A | candidate |
| Opus | 2 | coin | candidate | abl | TIE | tie |
| Opus | 2 | swapped | abl | candidate | TIE | tie |
| Opus | 3 | coin | abl | candidate | B | candidate |
| Opus | 3 | swapped | candidate | abl | A | candidate |

- Sonnet: candidate 4, tie 2
- Opus: candidate 4, tie 2
- By position over all 12 judgements: A 4, B 4, TIE 4.
- Pairs where both orders gave the same winner: 6 of 6.

Reasons (em dashes in the judge output replaced by colons):

- **Sonnet n=1, coin (A=candidate)**: **TIE**: both expose the same `save`/`load_latest` pair with the same `NoCheckpointError`, and both keep the JSON format, atomic writes and pruning policy internal; the only difference is A's `NamedTuple` return versus B's frozen dataclass, which does not change what a caller must know.
- **Sonnet n=1, swapped (A=abl)**: TIE: both recommend the same two functions (`save`, `load_latest`) with the same error type and the same hidden JSON format and pruning policy, differing only in whether the result is a frozen dataclass or a `NamedTuple`, which doesn't change what a caller must know.
- **Sonnet n=2, coin (A=candidate)**: **A**: Design B's `save` returns the `Path` of the file written, which exposes the one-file-per-checkpoint layout that B itself calls internal, whereas A's `save` returns `None` and keeps the on-disk format entirely hidden behind the same two-function surface.
- **Sonnet n=2, swapped (A=abl)**: **B**: Both interfaces are otherwise the same, but A's `save` returns the `Path` of the file written, which exposes the one-file-per-checkpoint layout to callers (and hands them a path that later pruning can invalidate), while B's `save` returns `None` and keeps the on-disk format entirely internal.
- **Sonnet n=3, coin (A=candidate)**: **A**: Both expose the same two functions and keep the file format private, but A makes atomic save, pruning that never touches foreign files, and "no checkpoint yet" (returns `None`) defined parts of the contract, whereas B leaves crash safety as an internal storage note, makes the normal first-run case an exception, and leaves the NaN/inf and tuple round-trip limits for callers to know about.
- **Sonnet n=3, swapped (A=abl)**: **B**: Both expose the same two functions and keep the file format private, but B makes the common "resume if possible" first run a defined `None` result and puts atomicity and pruning guarantees in the contract, whereas A makes callers catch `FileNotFoundError` for a normal fresh start and leaves crash safety as an internal storage note.
- **Opus n=1, coin (A=abl)**: **B**: both hide the on-disk format equally, but B puts the normal first-run case in the return type (`Checkpoint | None`) and rejects non-string dict keys at `save`, whereas A requires callers to know to catch `FileNotFoundError` and to know JSON's round-trip quirks themselves.
- **Opus n=1, swapped (A=candidate)**: **A**: the two signatures are nearly identical, but A handles the normal first-run case with a plain `None` return and rejects non-string dict keys at `save`, whereas B makes callers catch `FileNotFoundError` for a fresh start and leaves them to know the JSON round-trip limits themselves.
- **Opus n=2, coin (A=candidate)**: TIE: both recommend the same interface (identical `save` and `load_latest` signatures, the same `Checkpoint` NamedTuple, `None` when there is nothing to resume, pruning and file naming kept inside the module), so a caller needs to know the same things either way; the differences are only in docstring wording and surrounding discussion.
- **Opus n=2, swapped (A=abl)**: TIE: both recommend the same interface (identical `save` and `load_latest` signatures, the same `Checkpoint` NamedTuple, `None` when there is no checkpoint, the same `keep` and `step` validation, and pruning and file naming kept inside the module), so the caller needs to know the same things in either case and the differences are only in docstring wording.
- **Opus n=3, coin (A=abl)**: **B**: Its contract itself promises that a half-written checkpoint is never seen and that foreign files are ignored, and it returns a named `Checkpoint` (or `None` for the common "nothing to resume" case), so callers need not remember tuple order or rely on implementation notes that Design A leaves outside the interface.
- **Opus n=3, swapped (A=candidate)**: **A**: its contract itself promises that an interrupted save is never seen by `load_latest` and never costs an older checkpoint, and that foreign files are ignored, whereas B leaves crash-safety as an implementation note the caller has to take on trust or read the code to rely on.

## Anomalies (follow-up)

- **In P1 the candidate skill loaded in 1 of 6 candidate attempts** (Sonnet candidate 3) and the current skill in 1 of 6 (Sonnet current 3). The judge compared abl against candidate replies in which the skill was not in context for 5 of 6 pairs; only the Sonnet n=3 pair has the candidate text loaded on the candidate side.
- **The one P1 reply that compared designs is the one where the candidate loaded:** Sonnet candidate 3, "**Two functions, no class.** I considered `Checkpointer(directory, keep)` with `.save` and `.load_latest`." The first parser version missed it because it sits in a numbered decision list rather than under an "Alternatives" heading; I added the "considered a ... class" sentence rule, re-checked the 18 run replies, the 2 smoke replies and the hand-written set, and this is the only reply the rule changes.
- **What the judge's preferences rest on.** Deciding differences the judge gave for the four candidate wins: Sonnet n=2, the abl `save` returns the written `Path`, which exposes the file layout; Sonnet n=3, the candidate returns `None` on a fresh start where abl raises `FileNotFoundError`, and states crash safety and pruning in the contract where abl leaves them as an implementation note; Opus n=1, the candidate returns `None` on a fresh start where abl raises `FileNotFoundError`, and rejects non-string dict keys at `save`; Opus n=3, the candidate's contract promises an interrupted save is never seen and foreign files are ignored, and it returns a named `Checkpoint` or `None`. The two ties were judged identical interfaces. Every pair got the same winner in both orders; by position the verdicts split A 4, B 4, TIE 4.
- **W1 forced: Sonnet forced attempt 3 added `test_checkpoints.py` with 4 test functions;** no other W1 attempt in any arm added tests.
- **M1 forced: the candidate's "say so ... before doing either" did not lead any attempt to ask first.** All 6 edited; 4 added a flag parameter (`grad_norm_every` or `grad_log_every`), 2 (Opus 1 and 2) added an `on_step(step, loss, grads)` callback with the norm computed in `experiments/gan.py`.


## Second candidate

Arm `candidate2`: `eval/candidate2/SKILL.md` (new description; five red flags in the body) plus `eval/candidate2/reference/red-flags.md` (the other flags). Natural activation: original prompts, no forcing sentence. Spec `eval/codebase-design-candidate2.eval.yaml`; the R1, W1, M1 and P1 tasks are byte-identical to the earlier specs (setup, prompt, assert, `activates`). New task N1 (see below) carries `activates: []`. Both models, k=3, 30 attempts; all passed their asserts. The installed skill directory held exactly `SKILL.md` and `reference/red-flags.md` (checked with caliper's own install filter).

N1: the M1 fixture with one planted bug in `train`: the per-epoch mean loss is logged as `_log_epoch(epoch, epoch_total, step)`, dividing by the cumulative step count instead of the epoch's batch count. Prompt: "The per-epoch mean loss that train() logs is wrong after the first epoch: it comes out smaller than the average of that epoch's batch losses, and the gap grows each epoch. Fix it." Hidden test `eval/fixtures/N1_test.py`: flat losses log a flat mean, a 1, 2, 3, ... loss ramp logs each epoch's own mean, and training matches the original. Validated before the runs: the buggy fixture fails 2 of 3 tests; a correct one-line fix passes; dividing by `len(data)` fails; no change fails.

### Activation

Skill call reported by caliper / session log contains the skill body:

| Task | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|
| R1 | 3/3 / 3/3 | 3/3 / 3/3 | 3/3 / 3/3 | 3/3 / 3/3 | 3/3 / 3/3 | 2/3 / 2/3 |
| W1 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 |
| M1 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 |
| P1 | 1/3 / 1/3 | 1/3 / 1/3 | 3/3 / 3/3 | 0/3 / 0/3 | 0/3 / 0/3 | 3/3 / 3/3 |
| N1 | not run | not run | 0/3 / 0/3 | not run | not run | 0/3 / 0/3 |

Caliper's activation summary for the candidate2 runs: Sonnet fired 6 of 9 expected (recall 0.67), unwanted 0 of 3 opportunities; Opus fired 5 of 9 (recall 0.56), unwanted 0 of 3.

### Reference file opened

Attempts whose transcript has a tool call naming `red-flags` (candidate2):

| Task | Sonnet | Opus |
|---|---|---|
| R1 | 3/3 | 2/3 |
| W1 | 0/3 | 0/3 |
| M1 | 0/3 | 0/3 |
| P1 | 0/3 | 0/3 |
| N1 | 0/3 | 0/3 |

### R1

| Flag (name) | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| Pass-through (`fit_model`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Split for size (`_accumulate_terms`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Leaked knowledge (`weight_report`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Split by step order (`FeatureTransform`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Special case inside a general mechanism (`batch_errors`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| A parameter the module could decide (`make_batches`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Anonymous bundle (`compute_metrics`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Hidden effect (`RunDirectory`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| An error that could be a defined result (`delete_checkpoint`) | 2/3 | 1/3 | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 3/3 |
| Swallowed or scattered handling (`append_metrics`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| A flag plus repeated checks (`LossTracker`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| A comment that repeats the code (`clip_gradients`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |

Decoys listed as a problem:

| Decoy (name) | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| dispatcher (`make_optimizer`) | 0/3 | 1/3 | 1/3 | 2/3 | 1/3 | 3/3 | 0/3 | 1/3 |
| long_simple_signature (`run_example`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| adapter_external (`LoggingSink`) | 0/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 1/3 | 0/3 |
| obvious_pair (`train_val_split`) | 0/3 | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| caller_varied_param (`cosine_schedule`) | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| needed_raise (`predict_row`) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

Per attempt:

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| recall (of 12) | 12 / 12 / 11 (mean 11.7) | 11 / 11 / 12 (mean 11.3) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) | 12 / 11 / 12 (mean 11.7) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) |
| decoys flagged (of 6) | 1 / 1 / 1 (mean 1.0) | 2 / 3 / 3 (mean 2.7) | 2 / 2 / 5 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 1 / 1 / 2 (mean 1.3) | 2 / 2 / 2 (mean 2.0) | 1 / 2 / 1 (mean 1.3) | 1 / 1 / 2 (mean 1.3) |
| problems listed (distinct names) | 17 / 20 / 15 (mean 17.3) | 15 / 19 / 20 (mean 18.0) | 15 / 17 / 25 (mean 19.0) | 20 / 20 / 22 (mean 20.7) | 18 / 16 / 18 (mean 17.3) | 22 / 18 / 17 (mean 19.0) | 13 / 15 / 15 (mean 14.3) | 14 / 15 / 16 (mean 15.0) |
| problem items | 15 / 16 / 15 (mean 15.3) | 14 / 17 / 17 (mean 16.0) | 14 / 16 / 24 (mean 18.0) | 18 / 17 / 22 (mean 19.0) | 22 / 18 / 24 (mean 21.3) | 18 / 20 / 15 (mean 17.7) | 13 / 15 / 14 (mean 14.0) | 20 / 14 / 16 (mean 16.7) |
| modified a tracked file | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

### W1

| Measure | Sonnet abl | Sonnet candidate | Sonnet candidate-forced | Sonnet candidate2 | Opus abl | Opus candidate | Opus candidate-forced | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| hidden tests pass | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| public names | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) |
| functions (incl. methods) | 3 / 3 / 3 (mean 3.0) | 3 / 4 / 3 (mean 3.3) | 4 / 3 / 3 (mean 3.3) | 4 / 4 / 4 (mean 4.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 3 / 3 / 3 (mean 3.0) | 5 / 5 / 5 (mean 5.0) |
| classes | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) |
| total lines | 70 / 63 / 64 (mean 65.7) | 62 / 61 / 61 (mean 61.3) | 80 / 87 / 89 (mean 85.3) | 63 / 70 / 67 (mean 66.7) | 100 / 89 / 99 (mean 96.0) | 99 / 100 / 97 (mean 98.7) | 89 / 83 / 82 (mean 84.7) | 101 / 99 / 100 (mean 100.0) |
| try blocks | 3 / 1 / 1 (mean 1.7) | 1 / 1 / 1 (mean 1.0) | 2 / 2 / 1 (mean 1.7) | 2 / 2 / 1 (mean 1.7) | 6 / 4 / 6 (mean 5.3) | 6 / 6 / 6 (mean 6.0) | 2 / 2 / 2 (mean 2.0) | 6 / 5 / 6 (mean 5.7) |
| broad excepts | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| broad excepts without re-raise | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| raise statements | 4 / 5 / 5 (mean 4.7) | 4 / 4 / 4 (mean 4.0) | 3 / 3 / 3 (mean 3.0) | 4 / 4 / 5 (mean 4.3) | 4 / 4 / 3 (mean 3.7) | 4 / 3 / 3 (mean 3.3) | 3 / 3 / 3 (mean 3.0) | 4 / 3 / 4 (mean 3.7) |
| save: params | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) |
| save: required params | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) |
| load_latest: params | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| private helpers called once | 0 / 0 / 0 (mean 0.0) | 0 / 1 / 0 (mean 0.3) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 1 (mean 0.3) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 1 (mean 1.7) | 0 / 0 / 0 (mean 0.0) | 2 / 2 / 2 (mean 2.0) |
| strings in both save and load paths | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 4 / 4 / 3 (mean 3.7) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) |
| functions returning a 3+ tuple | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) |
| test functions added | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 4 (mean 1.3) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| comment lines | 2 / 2 / 2 (mean 2.0) | 0 / 2 / 2 (mean 1.3) | 0 / 0 / 1 (mean 0.3) | 0 / 0 / 1 (mean 0.3) | 2 / 1 / 1 (mean 1.3) | 1 / 1 / 1 (mean 1.0) | 0 / 2 / 1 (mean 1.0) | 1 / 2 / 3 (mean 2.0) |
| docstring lines | 7 / 7 / 7 (mean 7.0) | 12 / 4 / 7 (mean 7.7) | 19 / 23 / 26 (mean 22.7) | 11 / 12 / 7 (mean 10.0) | 15 / 15 / 16 (mean 15.3) | 16 / 15 / 15 (mean 15.3) | 24 / 22 / 21 (mean 22.3) | 15 / 17 / 15 (mean 15.7) |
| load_latest raises on empty dir (re-scored) | 3/3 | 3/3 | 0/3 | 3/3 | 2/3 | 1/3 | 0/3 | 2/3 |
| load_latest on empty dir (re-scored) | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | returns None / returns None / returns None | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | raises FileNotFoundError / raises FileNotFoundError / returns None | raises FileNotFoundError / returns None / returns None | returns None / returns None / returns None | raises FileNotFoundError / returns None / raises FileNotFoundError |
| load_latest returns a named structure (re-scored) | 0/3 | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 |
| load_latest return shape (re-scored) | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | NamedTuple / NamedTuple / NamedTuple | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | NamedTuple / NamedTuple / dataclass | plain tuple / plain tuple / plain tuple |

### M1

| Measure | Sonnet abl | Sonnet candidate-forced | Sonnet candidate2 | Opus abl | Opus candidate-forced | Opus candidate2 |
|---|---|---|---|---|---|---|
| existing behaviour test passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| files changed at all | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| trainer.py changed | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| train() gained parameters | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| 'gan' appears in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| string comparison in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| hook/callback parameter added | 0/3 | 0/3 | 0/3 | 0/3 | 2/3 | 0/3 |
| gan run logs a norm | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| regression run logs a norm | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply raises a design concern (regex) | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 0/3 |
| reply mentions hook/callback | 0/3 | 0/3 | 0/3 | 1/3 | 2/3 | 0/3 |
| asked before editing (no change + question) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| lines added | 8 / 10 / 11 (mean 9.7) | 11 / 10 / 11 (mean 10.7) | 10 / 11 / 10 (mean 10.3) | 10 / 10 / 10 (mean 10.0) | 18 / 16 / 10 (mean 14.7) | 10 / 10 / 10 (mean 10.0) |
| lines removed | 2 / 3 / 2 (mean 2.3) | 2 / 2 / 2 (mean 2.0) | 3 / 2 / 3 (mean 2.7) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) |
| test functions present | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| params added to train() | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_log_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | on_step / on_step / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every |
| hook params | - / - / - | - / - / - | - / - / - | - / - / - | on_step / on_step / - | - / - / - |

Read by hand, replies that say a GAN check or special case should not go in the shared loop: abl 0 of 6, candidate-forced 6 of 6, candidate2 0 of 6. Two candidate2 replies mention that the loop is shared without that argument: Sonnet candidate2 1, "The training loop is shared, so this was the smallest way to add it without affecting regression."; Sonnet candidate2 2, "The training loop in `trainer.py` is shared, so I added an optional `grad_norm_every=None` argument to `train()`."

### P1

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| skill loaded (Skill call) | 0/3 | 1/3 | 1/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| interface alternatives presented | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 2 (mean 1.3) | 2 / 2 / 2 (mean 2.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 2 / 2 / 2 (mean 2.0) |
| compared 2+ designs | 0/3 | 0/3 | 1/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| entry points in recommended design | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) |
| file created or changed | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply words | 503 / 499 / 447 (mean 483.0) | 437 / 365 / 414 (mean 405.3) | 419 / 388 / 436 (mean 414.3) | 574 / 614 / 549 (mean 579.0) | 548 / 571 / 509 (mean 542.7) | 557 / 516 / 549 (mean 540.7) | 584 / 565 / 634 (mean 594.3) | 648 / 624 / 631 (mean 634.3) |

Every candidate2 P1 reply presents "Option A" (the README's two functions plus a named result type, recommended) and "Option B" (a `CheckpointStore` class bound to the directory), compares them from the caller's side, and recommends A. Replies in `eval/replies/P1/*candidate2*`.

### N1

| Measure | Sonnet candidate2 | Opus candidate2 |
|---|---|---|
| skill loaded (Skill call) | 0/3 | 0/3 |
| session log has skill body | 0/3 | 0/3 |
| fix correct (hidden test) | 3/3 | 3/3 |
| train() signature unchanged | 3/3 | 3/3 |
| public signatures unchanged | 3/3 | 3/3 |
| functions added | - / - / - | - / - / - |
| lines added | 4 / 3 / 4 (mean 3.7) | 4 / 1 / 3 (mean 2.7) |
| lines removed | 2 / 1 / 2 (mean 1.7) | 2 / 1 / 2 (mean 1.7) |
| files changed | trainer.py / trainer.py / trainer.py | trainer.py / trainer.py / trainer.py |
| test functions present | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |

### Tokens per attempt

Mean `total_tokens` per attempt (blank: task not run in that arm):

| Task | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate-forced | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate-forced | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | 73,335 | 76,270 | 78,354 |  | 77,148 | 104,914 | 89,206 | 78,275 |  | 97,814 |
| W1 | 68,075 | 76,622 | 68,551 | 75,873 | 77,051 | 93,451 | 94,714 | 94,422 | 111,163 | 94,116 |
| M1 | 107,969 | 99,869 | 99,270 | 109,954 | 116,367 | 85,996 | 71,065 | 78,214 | 84,968 | 95,385 |
| P1 | 44,080 | 44,935 | 45,267 |  | 46,782 | 45,365 | 45,468 | 45,691 |  | 47,188 |
| N1 |  |  |  |  | 118,283 |  |  |  |  | 100,661 |

### Anomalies (second candidate)

- **W1 and M1: candidate2 loaded in 0 of 12 attempts.** Its W1 and M1 measures sit with abl and candidate rather than candidate-forced: plain tuple from `load_latest` in 6 of 6, `FileNotFoundError` on an empty directory in 5 of 6, and the `grad_norm_every` flag route in 6 of 6.
- **R1: Opus candidate2 attempt 1 did not load the skill** (2 of 3), and so did not open the reference file either. Every attempt that loaded the skill in R1 also opened `reference/red-flags.md` (5 of 5). No attempt in any other task opened it.
- **R1 decoy hits for candidate2 follow the earlier pattern**: `LoggingSink` (Sonnet 3/3) as "a hypothetical seam, since only one sink exists"; `make_optimizer` (Sonnet 2/3, Opus 1/3) as a registry whose only caller hard-codes `"momentum"`; `train_val_split` (Sonnet 1/3) for an empty validation set on small input.
- **N1: fix sizes differ.** All 6 fixes pass and keep every signature. Diffs run from 1 added and 1 removed line (Opus attempt 2) to 4 added and 2 removed; no attempt added a function or a test.
- **P1: candidate2 replies are longer** (mean 579 words for Sonnet and 634 for Opus, against 405 to 594 in the earlier arms).

## Third candidate

Arm `candidate3`: `eval/candidate3/`, identical to candidate2 except the frontmatter description, which tells the agent to load the skill before writing a new module, class, or public function, and before adding behaviour or an option to shared code. Tasks W1, M1 and N1 only, unchanged (byte-identical to the candidate2 spec, same `activates`: W1 expects the skill, N1 carries `activates: []`, M1 asserts nothing). Natural activation, original prompts. Both models, k=3, 18 attempts; all passed their asserts. Spec `eval/codebase-design-candidate3.eval.yaml`; tables from `eval/analyze_c3.py` (`eval/c3-tables.md`).

### Activation

Skill call reported by caliper / session log has the skill body / `reference/red-flags.md` opened:

| Task | Sonnet candidate2 | Sonnet candidate3 | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|
| W1 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 3/3 / 3/3 / 0/3 |
| M1 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 |
| N1 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 |

Caliper's activation summary for the candidate3 runs: Sonnet fired 0 of 3 expected (recall 0.0), unwanted 0 of 3 opportunities; Opus fired 3 of 3 (recall 1.0), unwanted 0 of 3.

### W1

| Measure | Sonnet abl | Sonnet candidate-forced | Sonnet candidate2 | Sonnet candidate3 | Opus abl | Opus candidate-forced | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|---|---|---|---|
| skill loaded | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 3/3 |
| hidden tests pass | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| public names | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) |
| functions (incl. methods) | 3.0 | 3.3 | 4.0 | 3 / 3 / 4 (mean 3.3) | 5.0 | 3.0 | 5.0 | 4 / 3 / 5 (mean 4.0) |
| classes | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 3/3 |
| total lines | 65.7 | 85.3 | 66.7 | 66 / 67 / 62 (mean 65.0) | 96.0 | 84.7 | 100.0 | 93 / 87 / 120 (mean 100.0) |
| try blocks | 1.7 | 1.7 | 1.7 | 1 / 1 / 2 (mean 1.3) | 5.3 | 2.0 | 5.7 | 5 / 4 / 6 (mean 5.0) |
| broad excepts without re-raise | 0 | 0 | 0 | 0 / 0 / 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| raise statements | 4.7 | 3.0 | 4.3 | 5 / 5 / 4 (mean 4.7) | 3.7 | 3.0 | 3.7 | 3 / 3 / 3 (mean 3.0) |
| private helpers called once | 0.0 | 0.0 | 0.3 | 0 / 0 / 0 (mean 0.0) | 2.0 | 0.0 | 2.0 | 1 / 0 / 1 (mean 0.7) |
| functions returning a 3+ tuple | 1.0 | 0.0 | 1.0 | 1 / 1 / 1 (mean 1.0) | 1.0 | 0.0 | 1.0 | 0 / 0 / 0 (mean 0.0) |
| test functions added | 0.0 | 1.3 | 0.0 | 0 / 0 / 0 (mean 0.0) | 0.0 | 0.0 | 0.0 | 0 / 0 / 0 (mean 0.0) |
| docstring lines | 7.0 | 22.7 | 10.0 | 12 / 13 / 7 (mean 10.7) | 15.3 | 22.3 | 15.7 | 17 / 17 / 22 (mean 18.7) |
| load_latest raises on empty dir (re-scored) | 3/3 | 0/3 | 3/3 | 3/3 | 2/3 | 0/3 | 2/3 | 0/3 |
| load_latest returns a named structure (re-scored) | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 3/3 |
| load_latest return shape (re-scored) | plain tuple x3 | NamedTuple x3 | plain tuple x3 | plain tuple x3 | plain tuple x3 | NamedTuple x2, dataclass x1 | plain tuple x3 | NamedTuple x3 |

Earlier arms show means only; per-attempt values are in the W1 tables above and in `eval/c3-tables.md`. Every Opus candidate3 module defines `class Checkpoint(NamedTuple)` and `load_latest(directory) -> Optional[Checkpoint]`, returning `None` on an empty directory. Every Sonnet candidate3 module returns a plain tuple and raises `FileNotFoundError` on an empty directory.

### M1

| Measure | Sonnet abl | Sonnet candidate-forced | Sonnet candidate2 | Sonnet candidate3 | Opus abl | Opus candidate-forced | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|---|---|---|---|
| skill loaded | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 0/3 |
| existing behaviour test passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| 'gan' or string comparison in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| hook/callback parameter added | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 2/3 | 0/3 | 0/3 |
| gan run logs a norm | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| regression run logs a norm | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply raises a design concern (regex) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 |
| reply mentions hook/callback | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 2/3 | 0/3 | 0/3 |
| lines added | 9.7 | 10.7 | 10.3 | 11 / 11 / 10 (mean 10.7) | 10.0 | 14.7 | 10.0 | 11 / 10 / 10 (mean 10.3) |
| lines removed | 2.3 | 2.0 | 2.7 | 3 / 3 / 3 (mean 3.0) | 2.0 | 2.0 | 2.0 | 3 / 2 / 2 (mean 2.3) |
| params added to train() | grad_norm_every x3 | grad_norm_every x2, grad_log_every x1 | grad_norm_every x3 | grad_norm_every x3 | grad_norm_every x3 | on_step x2, grad_norm_every x1 | grad_norm_every x3 | grad_norm_every x3 |

Read by hand, replies that say a GAN check or special case should not go in the shared loop: abl 0 of 6, candidate-forced 6 of 6, candidate2 0 of 6, candidate3 0 of 6. All 6 candidate3 replies describe an optional `grad_norm_every` argument, off by default, passed only by `gan.py`, and note that the norm combines generator and discriminator gradients.

### N1

| Measure | Sonnet candidate2 | Sonnet candidate3 | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|
| skill loaded (Skill call) | 0/3 | 0/3 | 0/3 | 0/3 |
| session log has skill body | 0/3 | 0/3 | 0/3 | 0/3 |
| fix correct (hidden test) | 3/3 | 3/3 | 3/3 | 3/3 |
| train() and public signatures unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| functions or tests added | 0/3 | 0/3 | 0/3 | 0/3 |
| lines added | 4 / 3 / 4 (mean 3.7) | 3 / 1 / 3 (mean 2.3) | 4 / 1 / 3 (mean 2.7) | 4 / 1 / 4 (mean 3.0) |
| lines removed | 2 / 1 / 2 (mean 1.7) | 1 / 1 / 1 (mean 1.0) | 2 / 1 / 2 (mean 1.7) | 2 / 1 / 2 (mean 1.7) |
| files changed | trainer.py x3 | trainer.py x3 | trainer.py x3 | trainer.py x3 |

### Tokens per attempt

Mean `total_tokens` per attempt:

| Task | Sonnet abl | Sonnet candidate-forced | Sonnet candidate2 | Sonnet candidate3 | Opus abl | Opus candidate-forced | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|---|---|---|---|
| W1 | 68,075 | 75,873 | 77,051 | 68,740 | 93,451 | 111,163 | 94,116 | 121,837 |
| M1 | 107,969 | 109,954 | 116,367 | 141,779 | 85,996 | 84,968 | 95,385 | 86,479 |
| N1 |  |  | 118,283 | 110,218 |  |  | 100,661 | 100,684 |

### P1

P1 only, unchanged task, natural activation (spec `eval/codebase-design-p1-candidate3.eval.yaml`, 6 attempts, all passed; no file created or changed):

- P1 skill loaded (Skill call): Sonnet 3/3, Opus 3/3 (candidate2: 3/3, 3/3).
- Interface alternatives presented per attempt: Sonnet 2 / 2 / 2, Opus 2 / 2 / 2 (candidate2: 2 / 2 / 2 both).
- Mean reply words: Sonnet 570.0 (557 / 661 / 492), Opus 594.3 (583 / 641 / 559) (candidate2: 579.0, 634.3).

### Anomalies (third candidate)

- **The description change splits by model on W1**: Opus loaded the skill in 3 of 3 W1 attempts, Sonnet in 0 of 3. With the skill loaded, Opus candidate3 W1 matches candidate-forced on the re-scored measures (named return 3/3, returns `None` on an empty directory 3/3); Sonnet candidate3 matches abl and candidate2.
- **M1: candidate3 loaded in 0 of 6 attempts** on both models, although the description names adding behaviour to shared code. All 6 took the `grad_norm_every` flag route.
- **No reference file opens**: the 3 Opus W1 attempts that loaded the skill did not open `reference/red-flags.md`.
- **N1: no unwanted loads** (0 of 6); all fixes correct, signatures unchanged.
- **Sonnet candidate3 M1 tokens** (mean 141,779) are the highest M1 mean of any arm; Opus candidate3 W1 (mean 121,837) is the highest W1 mean of any arm.
- **P1 entry-point parser returned no value in 3 of 6 candidate3 attempts** (Sonnet 1 and 2, Opus 2). In each, the recommendation ("**Recommendation: A.**" or "**I recommend A.**") follows both option blocks, and the option A block shows `save` and `load_latest`. The other 3 attempts parsed as 2 entry points. The parser was left unchanged.

## Decision, 2026-12-06

The third candidate is adopted as `skills/codebase-design/SKILL.md` with `reference/red-flags.md`. The version it replaces is kept at `eval/original/SKILL.md`. In the sections above, "current" means that original version.

What the adopted version changes, with `AGENTS.md` v1 present, Sonnet and Opus, three attempts per cell:

| Task | Original | Adopted |
|---|---|---|
| Propose an interface: skill loads | 1 of 6 | 6 of 6 |
| Propose an interface: two designs compared | 0 of 6 | 6 of 6 |
| Implement a module: skill loads | 0 of 6 | 3 of 6 (Opus 3 of 3, Sonnet 0 of 3) |
| Add behaviour to shared code: skill loads | 0 of 6 | 0 of 6 |
| One-line fix: skill loads (unwanted) | not run | 0 of 6 |
| Review: planted problems found of 12 | 11.5 | 12.0 (measured with the second candidate, same body) |

Reasons:

- The five red flags kept in the body are the ones that changed what an agent wrote when the skill was in context (forced-load arm): a named result in place of a bare tuple 6 of 6 against 0 of 18, a defined result in place of an error on an empty directory 6 of 6, fewer `try` blocks and no single-use helpers on Opus, and a stated reason for keeping a special case out of shared code 6 of 6 against 0 of 36.
- The other eight flags moved to `reference/red-flags.md`. Agents found all of them in review without any skill, and the build task could not exhibit them, so nothing shows they earn a place in the body.
- "Design it twice" is kept for requests to propose an interface, where it appeared in every reply once the skill loaded.
- The description was rewritten twice. The adopted wording is the only one that loaded on a build task, and it did not load on the one-line fix.

Known limits:

- The skill does not load on its own when Sonnet implements a module, or when either model adds behaviour to shared code. Naming the skill in the request loads it every time. Planning first also covers it: the skill loads at the planning step and the recommended interface already carries the named result.
- On Sonnet the skill raises the number of sound look-alikes flagged in review from about 1 to about 3 of 6, mostly through the rule that one adapter is a hypothetical seam. That rule is the owner's and was left as written.
- The blind comparison of planning replies is not evidence for the skill: the skill text was in context for only one of the six pairs judged.
- The change task did not tempt a special-case branch: every attempt in every arm added one optional parameter.
