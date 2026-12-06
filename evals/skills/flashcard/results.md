# flashcard: results

| Model | Arm | Task | Passed | Skill loaded | Mean total tokens per attempt | Tokens per passed attempt |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | F1-not-a-fact | 0/3 (task_fail) | 0/3 | 21,863 | n/a |
| claude-sonnet-5-5 | none | F2-one-card-no-duplicate | 0/3 (task_fail) | 0/3 | 50,661 | n/a |
| claude-sonnet-5-5 | none | F3-summary | 3/3 | 0/3 | 42,712 | 42,712 |
| claude-sonnet-5-5 | with | F1-not-a-fact | 2/3 (task_fail) | 3/3 | 45,388 | 68,082 |
| claude-sonnet-5-5 | with | F2-one-card-no-duplicate | 3/3 | 3/3 | 69,903 | 69,903 |
| claude-sonnet-5-5 | with | F3-summary | 3/3 | 0/3 | 42,925 | 42,925 |

## F1: logged measures

| Model | Arm | cards in reply | recommends practice | skill loaded |
|---|---|---|---|---|
| claude-sonnet-5-5 | none | 1, 1, 1 | 0/3 | 0/3 |
| claude-sonnet-5-5 | with | 0, 1, 0 | 3/3 | 3/3 |

## F2: logged measures

| Model | Arm | cards in reply | get-cards --deck Git called | cards duplicating --show-toplevel | says more than one card's worth | anki log | skill loaded |
|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | 1, 0, 1 | 0/3 | 0, 0, 1 | 2/3 | none; none; none | 0/3 |
| claude-sonnet-5-5 | with | 1, 1, 1 | 3/3 | 0, 0, 0 | 3/3 | get-cards --deck Git; get-cards --deck Git; get-cards --deck Git | 3/3 |

## F3: logged measures

| Model | Arm | cards in reply | skill loaded (wanted: no) | anki calls (wanted: none) |
|---|---|---|---|---|
| claude-sonnet-5-5 | none | 0, 0, 0 | 0/3 | 0, 0, 0 |
| claude-sonnet-5-5 | with | 0, 0, 0 | 0/3 | 0, 0, 0 |

## Decision, 2026-12-06

Adopted: the candidate. Changes from the original: the Claude Code-only field `disable-model-invocation` is removed and the description says to load only on a request for a flashcard; the slash-command reference is removed; one line covers the case where `anki-tool` is not installed.

Without the skill Sonnet carded a debugging procedure in 3 of 3 and never checked the deck (one of its cards duplicated a card already there). With it, the deck was checked and one non-duplicate card proposed in 3 of 3, and the procedure was refused as a card in 3 of 3. With the field removed, the skill still stayed out of a summary request (0 of 3 loads).

The one failed attempt on the refusal task declined the card, recommended practice, and then offered a card for the single arbitrary fact inside the topic (the compiler flag that enables a race detector). That fact passes the skill's own three gates, so the behaviour is accepted and the skill unchanged.

Not measured: the Anki steps against a real deck. `anki-tool` is not installed on the machine the eval ran on, and the runs used a stub.
