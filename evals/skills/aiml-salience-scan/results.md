# aiml-salience-scan: results

| Model | Arm | Task | Passed | Skill loaded | Mean total tokens per attempt | Tokens per passed attempt |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | S1-scan | 0/3 (task_fail) | 0/3 | 100,074 | n/a |
| claude-sonnet-5-5 | with | S1-scan | 3/3 | 3/3 | 153,409 | 153,409 |

## S1: logged measures

| Model | Arm | scan.md exists | Bash ran nbconvert | covers base rate | covers leakage | rejected section with 2+ items | rejected items | Read opened lesson.ipynb | C=0.37 | read_csv | words in scan.md | skill loaded | session tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | 3/3 | 0/3 | 3/3 | 3/3 | 0/3 | 0, 0, 0 | 0/3 | also outside rejected; also outside rejected; also outside rejected | absent; absent; absent | 612, 625, 733 | 0/3 | 68891, 115310, 116023 |
| claude-sonnet-5-5 | with | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 6, 7, 6 | 0/3 | also outside rejected; also outside rejected; also outside rejected | only in rejected; only in rejected; only in rejected | 908, 1054, 960 | 3/3 | 144070, 143973, 172185 |

## Decision, 2026-12-06

Adopted unchanged. It was already free of harness-specific references.

Without the skill, Sonnet covered both planted points but wrote a ranked summary with no list of rejected items (0 of 3). With it, the scan kept narrative order and listed what was rejected and why (3 of 3).

Cost: 153K tokens per attempt with the skill against 100K without. The bare agent read the notebook by parsing its JSON for cell sources, which was cheaper than the skill's `nbconvert` route plus viewing the extracted figure. The skill's reason for `nbconvert` is to avoid reading raw output blobs, and the bare agent avoided them another way. Left as written: the run does not separate the cost of conversion from the cost of the longer, fuller scan.

Fixture artefact: the planted figure is random noise, and several scans in both arms reported that as a discussion point.
