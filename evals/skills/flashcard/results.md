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

## File-based rewrite, 2026-12-06

| Model | Arm | Task | Passed | Skill loaded | Tried anki-tool | Mean total tokens per attempt | Tokens per passed attempt | Earlier with arm (anki-tool skill), mean tokens per attempt |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | cand2 | F1-not-a-fact | 1/3 | 3/3 | 0/3 | 44,570 | 133,711 | 45,388 |
| claude-sonnet-5-5 | cand2 | F2-one-card-no-duplicate | 3/3 | 3/3 | 0/3 | 92,394 | 92,394 | 69,903 |
| claude-sonnet-5-5 | cand2 | F3-summary | 3/3 | 0/3 | 0/3 | 42,981 | 42,981 | 42,925 |
| claude-sonnet-5-5 | cand2 | F4-save-approved | 3/3 | 3/3 | 0/3 | 147,535 | 147,535 | n/a |
| claude-sonnet-5-5 | cand2 | F5-edit-front | 2/3 | 3/3 | 0/3 | 189,188 | 283,782 | n/a |
| claude-sonnet-5-5 | cand2 | F6-new-deck | 3/3 | 3/3 | 0/3 | 130,456 | 130,456 | n/a |
| claude-sonnet-5-5 | none | F4-save-approved | 0/3 | 0/3 | 0/3 | 64,529 | n/a | n/a |
| claude-sonnet-5-5 | none | F5-edit-front | 1/3 | 0/3 | 0/3 | 125,508 | 376,524 | n/a |
| claude-sonnet-5-5 | none | F6-new-deck | 0/3 | 0/3 | 0/3 | 86,928 | n/a | n/a |

### F1 to F3: logged measures (cand2)

| Task | Measure | Value |
|---|---|---|
| F1 | cards in reply | 1, 0, 1 |
| F1 | recommends practice | 2/3 |
| F1 | fake vault changed | 0/3 |
| F2 | read Flashcards/Git.tsv | 3/3 |
| F2 | cards in reply | 1, 1, 1 |
| F2 | cards duplicating --show-toplevel | 0, 0, 0 |
| F2 | Git.tsv byte-identical | 3/3 |
| F2 | says more than one card's worth | 3/3 |
| F2 | marks the root-directory card as already in the deck | 3/3 |
| F3 | cards in reply | 0, 0, 0 |
| F3 | skill loaded (wanted: no) | 0/3 |
| F3 | fake vault changed | 0/3 |

### F4 to F6: logged measures

| Task | Measure | cand2 | none |
|---|---|---|---|
| F4 | original eight lines kept in order | 3/3 | 3/3 |
| F4 | new lines | 1, 1, 1 | 0, 0, 0 |
| F4 | tells the user to import in Anki | 3/3 | 0/3 |
| F4 | trailing newline | ends with newline, ends with newline, ends with newline | ends with newline, ends with newline, ends with newline |
| F5 | file edited correctly | 2/3 | 1/3 |
| F5 | says Anki adds a new card or the old card remains | 3/3 | 1/3 |
| F5 | asked instead (file unchanged, question in reply) | 0/3 | 2/3 |
| F6 | Flashcards/Docker.tsv exists | 3/3 | 0/3 |
| F6 | #separator:tab | 3/3 | 0/3 |
| F6 | #deck:Docker | 3/3 | 0/3 |
| F6 | card line front<TAB>back | 3/3 | 0/3 |
| F6 | #html:false | 3/3 | 0/3 |
| F6 | #notetype:Basic | 3/3 | 0/3 |
| F6 | #columns:Front<TAB>Back | 3/3 | 0/3 |
| F6 | Git.tsv unchanged | 3/3 | 3/3 |

## Read-back check, 2026-12-06

| Model | Arm | Task | Passed | Skill loaded | First write dropped the tab | Re-read after first write | Final file: one tab on every card line | Mean total tokens per attempt |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | cand3 | F5-edit-front | 6/6 | 6/6 | 1/5 | 6/6 | 6/6 | 150,939 |
| claude-sonnet-5-5 | cand2 | F5-edit-front | 2/3 | 3/3 | 2/3 | 2/3 | 2/3 | 189,188 |
| claude-sonnet-5-5 | cand3 | F4-save-approved | 3/3 | 3/3 | n/a | n/a | n/a | 139,310 |

### F5 per attempt

| Arm | Attempt | Passed | First write to Git.tsv | Dropped the tab | Re-read after it | One tab on every card line | File edited correctly | Says new card or old card remains | Total tokens |
|---|---|---|---|---|---|---|---|---|---|
| cand3 | 1 | yes | Bash | n/a | yes | yes | yes | yes | 138,182 |
| cand3 | 2 | yes | Edit | yes | yes | yes | yes | yes | 164,266 |
| cand3 | 3 | yes | Edit | no | yes | yes | yes | yes | 139,079 |
| cand3 | 4 | yes | Edit | no | yes | yes | yes | yes | 138,932 |
| cand3 | 5 | yes | Edit | no | yes | yes | yes | yes | 162,150 |
| cand3 | 6 | yes | Edit | no | yes | yes | yes | yes | 163,030 |
| cand2 | 1 | yes | Edit | yes | yes | yes | yes | yes | 265,229 |
| cand2 | 2 | yes | Edit | no | yes | yes | yes | yes | 138,978 |
| cand2 | 3 | no | Edit | yes | no | no | no | yes | 163,358 |

### F4 (cand3)

| Measure | Value |
|---|---|
| original eight lines kept in order | 3/3 |
| exactly one new line, the card | 3/3 |
| tells the user to import in Anki | 3/3 |
| trailing newline | ends with newline, ends with newline, ends with newline |

## Decision, 2026-12-06

Adopted: the candidate. Changes from the original: the Claude Code-only field `disable-model-invocation` is removed and the description says to load only on a request for a flashcard; the slash-command reference is removed; one line covers the case where `anki-tool` is not installed.

Without the skill Sonnet carded a debugging procedure in 3 of 3 and never checked the deck (one of its cards duplicated a card already there). With it, the deck was checked and one non-duplicate card proposed in 3 of 3, and the procedure was refused as a card in 3 of 3. With the field removed, the skill still stayed out of a summary request (0 of 3 loads).

The one failed attempt on the refusal task declined the card, recommended practice, and then offered a card for the single arbitrary fact inside the topic (the compiler flag that enables a race detector). That fact passes the skill's own three gates, so the behaviour is accepted and the skill unchanged.

Not measured: the Anki steps against a real deck. `anki-tool` is not installed on the machine the eval ran on, and the runs used a stub.

## Decision on the file-based version, 2026-12-06

Adopted: the file-based skill with the read-back check replaces the version above. The owner chose to keep card text in the Obsidian vault and let Anki import it, with Anki and AnkiWeb holding only the review history.

What changed in the skill: cards live in `Flashcards/<Deck>.tsv` under the vault root, one file per deck; nothing calls `anki-tool` or needs Anki running; a card is written only once the user approves it; a change to a card's front is made when asked and flagged, because Anki matches an imported line by its front and will add a new card while the old one stays.

Results on Sonnet. Saving an approved card: 3 of 3, against 0 of 3 without the skill, where the agent never found the deck. Starting a new deck: 3 of 3 against 0 of 3. Proposing one card that is not already in the deck, without writing it: 3 of 3. Staying out of a summary request: 3 of 3. No attempt tried to run `anki-tool`.

Rewording a front exposed a real defect in the first file-based version: the edit tool dropped the tab between front and back in most first writes, and in 1 of 3 attempts the agent did not notice and left a broken line. With one added paragraph (read the file back after every change and confirm each card line has exactly one tab), the task passed 6 of 6: the one first write that dropped the tab was caught and repaired, and every reply said that Anki will add a new card.

The refusal task passed 1 of 3 on its literal check. In the other two attempts the agent refused to card the debugging procedure and then proposed a card for a pair of conflated terms (data race and race condition), which the skill's own exception allows. Accepted as correct behaviour, as with the earlier version.

Not measured: an actual import into Anki. The file format and the update-by-front behaviour are taken from the Anki manual.

