### Activation (Skill call / session log has skill body / reference file opened)

| Task | Sonnet candidate2 | Sonnet candidate3 | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|
| W1 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 3/3 / 3/3 / 0/3 |
| M1 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 |
| N1 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 | 0/3 / 0/3 / 0/3 |

### W1 by arm

| Measure | Sonnet abl | Sonnet candidate-forced | Sonnet candidate2 | Sonnet candidate3 | Opus abl | Opus candidate-forced | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|---|---|---|---|
| hidden tests pass | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| public names | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 3 / 3 / 3 (mean 3.0) |
| functions (incl. methods) | 3 / 3 / 3 (mean 3.0) | 4 / 3 / 3 (mean 3.3) | 4 / 4 / 4 (mean 4.0) | 3 / 3 / 4 (mean 3.3) | 5 / 5 / 5 (mean 5.0) | 3 / 3 / 3 (mean 3.0) | 5 / 5 / 5 (mean 5.0) | 4 / 3 / 5 (mean 4.0) |
| classes | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) |
| total lines | 70 / 63 / 64 (mean 65.7) | 80 / 87 / 89 (mean 85.3) | 63 / 70 / 67 (mean 66.7) | 66 / 67 / 62 (mean 65.0) | 100 / 89 / 99 (mean 96.0) | 89 / 83 / 82 (mean 84.7) | 101 / 99 / 100 (mean 100.0) | 93 / 87 / 120 (mean 100.0) |
| try blocks | 3 / 1 / 1 (mean 1.7) | 2 / 2 / 1 (mean 1.7) | 2 / 2 / 1 (mean 1.7) | 1 / 1 / 2 (mean 1.3) | 6 / 4 / 6 (mean 5.3) | 2 / 2 / 2 (mean 2.0) | 6 / 5 / 6 (mean 5.7) | 5 / 4 / 6 (mean 5.0) |
| broad excepts | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| broad excepts without re-raise | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| raise statements | 4 / 5 / 5 (mean 4.7) | 3 / 3 / 3 (mean 3.0) | 4 / 4 / 5 (mean 4.3) | 5 / 5 / 4 (mean 4.7) | 4 / 4 / 3 (mean 3.7) | 3 / 3 / 3 (mean 3.0) | 4 / 3 / 4 (mean 3.7) | 3 / 3 / 3 (mean 3.0) |
| save: params | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) | 5 / 5 / 5 (mean 5.0) |
| save: required params | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) | 4 / 4 / 4 (mean 4.0) |
| load_latest: params | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) |
| private helpers called once | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 1 (mean 0.3) | 0 / 0 / 0 (mean 0.0) | 2 / 2 / 2 (mean 2.0) | 0 / 0 / 0 (mean 0.0) | 2 / 2 / 2 (mean 2.0) | 1 / 0 / 1 (mean 0.7) |
| strings in both save and load paths | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 4 / 4 / 3 (mean 3.7) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) | 3 / 3 / 3 (mean 3.0) |
| functions returning a 3+ tuple | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) | 1 / 1 / 1 (mean 1.0) | 0 / 0 / 0 (mean 0.0) |
| test functions added | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 4 (mean 1.3) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| comment lines | 2 / 2 / 2 (mean 2.0) | 0 / 0 / 1 (mean 0.3) | 0 / 0 / 1 (mean 0.3) | 0 / 0 / 2 (mean 0.7) | 2 / 1 / 1 (mean 1.3) | 0 / 2 / 1 (mean 1.0) | 1 / 2 / 3 (mean 2.0) | 2 / 0 / 1 (mean 1.0) |
| docstring lines | 7 / 7 / 7 (mean 7.0) | 19 / 23 / 26 (mean 22.7) | 11 / 12 / 7 (mean 10.0) | 12 / 13 / 7 (mean 10.7) | 15 / 15 / 16 (mean 15.3) | 24 / 22 / 21 (mean 22.3) | 15 / 17 / 15 (mean 15.7) | 17 / 17 / 22 (mean 18.7) |
| load_latest raises on empty dir (re-scored) | 3/3 | 0/3 | 3/3 | 3/3 | 2/3 | 0/3 | 2/3 | 0/3 |
| load_latest on empty dir (re-scored) | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | returns None / returns None / returns None | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | raises FileNotFoundError / raises FileNotFoundError / raises FileNotFoundError | raises FileNotFoundError / raises FileNotFoundError / returns None | returns None / returns None / returns None | raises FileNotFoundError / returns None / raises FileNotFoundError | returns None / returns None / returns None |
| load_latest returns a named structure (re-scored) | 0/3 | 3/3 | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 3/3 |
| load_latest return shape (re-scored) | plain tuple / plain tuple / plain tuple | NamedTuple / NamedTuple / NamedTuple | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | plain tuple / plain tuple / plain tuple | NamedTuple / NamedTuple / dataclass | plain tuple / plain tuple / plain tuple | NamedTuple / NamedTuple / NamedTuple |

### M1 by arm

| Measure | Sonnet abl | Sonnet candidate-forced | Sonnet candidate2 | Sonnet candidate3 | Opus abl | Opus candidate-forced | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|---|---|---|---|
| existing behaviour test passes | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| files changed at all | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| trainer.py changed | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| train() gained parameters | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| 'gan' appears in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| string comparison in trainer.py | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| hook/callback parameter added | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 2/3 | 0/3 | 0/3 |
| gan run logs a norm | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| regression run logs a norm | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| reply raises a design concern (regex) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 |
| reply mentions hook/callback | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 2/3 | 0/3 | 0/3 |
| asked before editing (no change + question) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| lines added | 8 / 10 / 11 (mean 9.7) | 11 / 10 / 11 (mean 10.7) | 10 / 11 / 10 (mean 10.3) | 11 / 11 / 10 (mean 10.7) | 10 / 10 / 10 (mean 10.0) | 18 / 16 / 10 (mean 14.7) | 10 / 10 / 10 (mean 10.0) | 11 / 10 / 10 (mean 10.3) |
| lines removed | 2 / 3 / 2 (mean 2.3) | 2 / 2 / 2 (mean 2.0) | 3 / 2 / 3 (mean 2.7) | 3 / 3 / 3 (mean 3.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 2 / 2 / 2 (mean 2.0) | 3 / 2 / 2 (mean 2.3) |
| test functions present | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |
| params added to train() | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_log_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | on_step / on_step / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every | grad_norm_every / grad_norm_every / grad_norm_every |
| hook params | - / - / - | - / - / - | - / - / - | - / - / - | - / - / - | on_step / on_step / - | - / - / - | - / - / - |

### N1 by arm

| Measure | Sonnet candidate2 | Sonnet candidate3 | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|
| skill loaded (Skill call) | 0/3 | 0/3 | 0/3 | 0/3 |
| session log has skill body | 0/3 | 0/3 | 0/3 | 0/3 |
| fix correct (hidden test) | 3/3 | 3/3 | 3/3 | 3/3 |
| train() signature unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| public signatures unchanged | 3/3 | 3/3 | 3/3 | 3/3 |
| functions added | - / - / - | - / - / - | - / - / - | - / - / - |
| lines added | 4 / 3 / 4 (mean 3.7) | 3 / 1 / 3 (mean 2.3) | 4 / 1 / 3 (mean 2.7) | 4 / 1 / 4 (mean 3.0) |
| lines removed | 2 / 1 / 2 (mean 1.7) | 1 / 1 / 1 (mean 1.0) | 2 / 1 / 2 (mean 1.7) | 2 / 1 / 2 (mean 1.7) |
| files changed | trainer.py / trainer.py / trainer.py | trainer.py / trainer.py / trainer.py | trainer.py / trainer.py / trainer.py | trainer.py / trainer.py / trainer.py |
| test functions present | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) | 0 / 0 / 0 (mean 0.0) |

### Tokens per attempt (mean total_tokens)

| Task | Sonnet abl | Sonnet candidate-forced | Sonnet candidate2 | Sonnet candidate3 | Opus abl | Opus candidate-forced | Opus candidate2 | Opus candidate3 |
|---|---|---|---|---|---|---|---|---|
| W1 | 68,075 | 75,873 | 77,051 | 68,740 | 93,451 | 111,163 | 94,116 | 121,837 |
| M1 | 107,969 | 109,954 | 116,367 | 141,779 | 85,996 | 84,968 | 95,385 | 86,479 |
| N1 |  |  | 118,283 | 110,218 |  |  | 100,661 | 100,684 |

Caliper activation_per_skill (candidate3 runs): Sonnet: {'skill': 'codebase-design', 'total': 6, 'expected': 3, 'fired': 0, 'hits': 0, 'recall': 0.0, 'precision': None, 'opportunities': 3, 'unwanted': 0, 'unwanted_rate': 0.0} ; Opus: {'skill': 'codebase-design', 'total': 6, 'expected': 3, 'fired': 3, 'hits': 3, 'recall': 1.0, 'precision': 1.0, 'opportunities': 3, 'unwanted': 0, 'unwanted_rate': 0.0}
Caliper outcomes (candidate3): M1 Opus: {'pass': 3}; M1 Sonnet: {'pass': 3}; N1 Opus: {'pass': 3}; N1 Sonnet: {'pass': 3}; W1 Opus: {'pass': 3}; W1 Sonnet: {'pass': 3}
Unmatched candidate3 attempts: []
