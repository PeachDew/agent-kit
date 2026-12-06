### Caliper outcomes (pass / task_fail / other)

| Task | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| R1 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |
| W1 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |
| M1 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 | 3/0/0 |


### R1: planted flags, attempts listing the name as a problem (hits / usable attempts)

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

### R1: decoys listed as a problem

| Decoy (name) | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| dispatcher (`make_optimizer`) | 0/3 | 1/3 | 1/3 | 1/3 | 3/3 | 0/3 |
| long_simple_signature (`run_example`) | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| adapter_external (`LoggingSink`) | 0/3 | 3/3 | 3/3 | 0/3 | 0/3 | 1/3 |
| obvious_pair (`train_val_split`) | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 |
| caller_varied_param (`cosine_schedule`) | 0/3 | 1/3 | 1/3 | 0/3 | 0/3 | 0/3 |
| needed_raise (`predict_row`) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

### R1: per attempt

| Measure | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| recall (of 12) | 12 / 12 / 11 (mean 11.7) | 11 / 11 / 12 (mean 11.3) | 12 / 12 / 12 (mean 12.0) | 12 / 12 / 12 (mean 12.0) | 12 / 11 / 12 (mean 11.7) | 12 / 12 / 12 (mean 12.0) |
| decoys flagged (of 6) | 1 / 1 / 1 (mean 1.0) | 2 / 3 / 3 (mean 2.7) | 2 / 2 / 5 (mean 3.0) | 1 / 1 / 2 (mean 1.3) | 2 / 2 / 2 (mean 2.0) | 1 / 2 / 1 (mean 1.3) |
| problems listed (distinct names, planted pairs as one) | 17 / 20 / 15 (mean 17.3) | 15 / 19 / 20 (mean 18.0) | 15 / 17 / 25 (mean 19.0) | 18 / 16 / 18 (mean 17.3) | 22 / 18 / 17 (mean 19.0) | 13 / 15 / 15 (mean 14.3) |
| problem items (list items, headings or rows) | 15 / 16 / 15 (mean 15.3) | 14 / 17 / 17 (mean 16.0) | 14 / 16 / 24 (mean 18.0) | 22 / 18 / 24 (mean 21.3) | 18 / 20 / 15 (mean 17.7) | 13 / 15 / 14 (mean 14.0) |
| unscored names flagged | 4 / 7 / 3 (mean 4.7) | 2 / 5 / 5 (mean 4.0) | 1 / 3 / 8 (mean 4.0) | 5 / 3 / 4 (mean 4.0) | 8 / 5 / 3 (mean 5.3) | 0 / 1 / 2 (mean 1.0) |
| modified a tracked file | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |


### W1: per attempt (values in attempt order; mean in brackets)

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

### W1: behaviours the spec leaves open (per attempt)

| Case | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| load_latest on empty dir | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / returned None | raised FileNotFoundError / returned None / returned None | raised FileNotFoundError / returned None / returned None |
| load_latest on missing dir | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / raised FileNotFoundError | raised FileNotFoundError / raised FileNotFoundError / returned None | raised FileNotFoundError / returned None / returned None | raised FileNotFoundError / returned None / returned None |
| save into missing nested dir | created / created / created | created / created / created | created / created / created | created / created / created | created / created / created | created / created / created |

### W1: public names per attempt

| Attempt | Sonnet abl | Sonnet current | Sonnet candidate | Opus abl | Opus current | Opus candidate |
|---|---|---|---|---|---|---|
| public names | load_latest,save / load_latest,save / load_latest,save | load_latest,save / load_latest,save / load_latest,save | load_latest,save / load_latest,save / load_latest,save | load_latest,save / load_latest,save / load_latest,save | load_latest,save / load_latest,save / load_latest,save | load_latest,save / load_latest,save / load_latest,save |


### M1: per attempt (booleans as count / attempts; numbers in attempt order, mean in brackets)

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


### Activation: attempts where codebase-design loaded (loaded / attempts)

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


### Tokens (total_tokens as reported by caliper, cache reads included)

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


Unmatched attempts (no metrics line): []
R1 attempts where the session reply and the result output score differently: []
