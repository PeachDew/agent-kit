### Activation (Skill call reported by caliper / session log has the skill body)

| Task | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|
| R1 | 3/3 / 3/3 | 3/3 / 3/3 | 3/3 / 3/3 | 3/3 / 3/3 | 3/3 / 3/3 | 2/3 / 2/3 |
| W1 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 |
| M1 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 | 0/3 / 0/3 |
| P1 | 1/3 / 1/3 | 1/3 / 1/3 | 3/3 / 3/3 | 0/3 / 0/3 | 0/3 / 0/3 | 3/3 / 3/3 |
| N1 | not run | not run | 0/3 / 0/3 | not run | not run | 0/3 / 0/3 |

### Reference file `reference/red-flags.md` opened (candidate2)

| Task | Sonnet | Opus |
|---|---|---|
| R1 | 3/3 | 2/3 |
| W1 | 0/3 | 0/3 |
| M1 | 0/3 | 0/3 |
| P1 | 0/3 | 0/3 |
| N1 | 0/3 | 0/3 |

### R1 planted flags (hits / attempts)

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

### R1 decoys listed as a problem

| Decoy (name) | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| dispatcher (`make_optimizer`) | 0/3 | 1/3 | 1/3 | 2/3 | 1/3 | 3/3 | 0/3 | 1/3 |
| long_simple_signature (`run_example`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| adapter_external (`LoggingSink`) | 0/3 | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 1/3 | 0/3 |
| obvious_pair (`train_val_split`) | 0/3 | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| caller_varied_param (`cosine_schedule`) | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| needed_raise (`predict_row`) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

### R1 per attempt

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| recall (of 12) | 12 / 12 / 11 (mean 11.7) | 11 / 11 / 12 (mean 11.3) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) | 12 / 11 / 12 (mean 11.7) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) |
| decoys flagged (of 6) | 1 / 1 / 1 (mean 1.0) | 2 / 3 / 3 (mean 2.7) | 2 / 2 / 5 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 1 / 1 / 2 (mean 1.3) | 2 / 2 / 2 (mean 2.0) | 1 / 2 / 1 (mean 1.3) | 1 / 1 / 2 (mean 1.3) |
| problems listed (distinct names) | 17 / 20 / 15 (mean 17.3) | 15 / 19 / 20 (mean 18.0) | 15 / 17 / 25 (mean 19.0) | 20 / 20 / 22 (mean 20.7) | 18 / 16 / 18 (mean 17.3) | 22 / 18 / 17 (mean 19.0) | 13 / 15 / 15 (mean 14.3) | 14 / 15 / 16 (mean 15.0) |
| problem items | 15 / 16 / 15 (mean 15.3) | 14 / 17 / 17 (mean 16.0) | 14 / 16 / 24 (mean 18.0) | 18 / 17 / 22 (mean 19.0) | 22 / 18 / 24 (mean 21.3) | 18 / 20 / 15 (mean 17.7) | 13 / 15 / 14 (mean 14.0) | 20 / 14 / 16 (mean 16.7) |
| modified a tracked file | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

### W1 by arm (per attempt; mean in brackets)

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

### M1 by arm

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

### P1 by arm

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|
| skill loaded (Skill call) | 0/3 | 1/3 | 1/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| interface alternatives presented | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 2 (mean 1.3) | 2 / 2 / 2 (mean 2.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 2 / 2 / 2 (mean 2.0) |
| compared 2+ designs | 0/3 | 0/3 | 1/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 |
| entry points in recommended design | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) |
| file created or changed | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply words | 503 / 499 / 447 (mean 483.0) | 437 / 365 / 414 (mean 405.3) | 419 / 388 / 436 (mean 414.3) | 574 / 614 / 549 (mean 579.0) | 548 / 571 / 509 (mean 542.7) | 557 / 516 / 549 (mean 540.7) | 584 / 565 / 634 (mean 594.3) | 648 / 624 / 631 (mean 634.3) |

### N1 (candidate2)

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

### Tokens per attempt (mean total_tokens)

| Task | Sonnet abl | Sonnet current | Sonnet candidate | Sonnet candidate-forced | Sonnet candidate2 | Opus abl | Opus current | Opus candidate | Opus candidate-forced | Opus candidate2 |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | 73,335 | 76,270 | 78,354 |  | 77,148 | 104,914 | 89,206 | 78,275 |  | 97,814 |
| W1 | 68,075 | 76,622 | 68,551 | 75,873 | 77,051 | 93,451 | 94,714 | 94,422 | 111,163 | 94,116 |
| M1 | 107,969 | 99,869 | 99,270 | 109,954 | 116,367 | 85,996 | 71,065 | 78,214 | 84,968 | 95,385 |
| P1 | 44,080 | 44,935 | 45,267 |  | 46,782 | 45,365 | 45,468 | 45,691 |  | 47,188 |
| N1 |  |  |  |  | 118,283 |  |  |  |  | 100,661 |

Caliper activation_per_skill (candidate2 runs): Sonnet: {'skill': 'codebase-design', 'total': 12, 'expected': 9, 'fired': 6, 'hits': 6, 'recall': 0.6666666666666666, 'precision': 1.0, 'opportunities': 3, 'unwanted': 0, 'unwanted_rate': 0.0} ; Opus: {'skill': 'codebase-design', 'total': 12, 'expected': 9, 'fired': 5, 'hits': 5, 'recall': 0.5555555555555556, 'precision': 1.0, 'opportunities': 3, 'unwanted': 0, 'unwanted_rate': 0.0}
Caliper outcomes (candidate2): M1 Opus: {'pass': 3}; M1 Sonnet: {'pass': 3}; N1 Opus: {'pass': 3}; N1 Sonnet: {'pass': 3}; P1 Opus: {'pass': 3}; P1 Sonnet: {'pass': 3}; R1 Opus: {'pass': 3}; R1 Sonnet: {'pass': 3}; W1 Opus: {'pass': 3}; W1 Sonnet: {'pass': 3}
Unmatched candidate2 attempts: []
