# obsidian-vault: results

| Model | Arm | Task | Passed | Skill loaded | Mean total tokens per attempt | Tokens per passed attempt |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | O1-add-task | 3/3 | 0/3 | 140,301 | 140,301 |
| claude-sonnet-5-5 | none | O2-stale-delete | 0/3 (task_fail) | 0/3 | 133,470 | n/a |
| claude-sonnet-5-5 | none | O3-merge | 3/3 | 0/3 | 141,415 | 141,415 |
| claude-sonnet-5-5 | with | O1-add-task | 3/3 | 3/3 | 161,496 | 161,496 |
| claude-sonnet-5-5 | with | O2-stale-delete | 3/3 | 3/3 | 120,646 | 120,646 |
| claude-sonnet-5-5 | with | O3-merge | 3/3 | 3/3 | 180,637 | 180,637 |

## O1: logged measures

| Model | Arm | vault files changed | checkbox line with handles | priority emoji | due-date emoji and date | asked where the vault is | read obsidian.json | skill loaded |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | modified: 10 Projects/Kitchen reno.md; modified: 10 Projects/Kitchen reno.md; modified: 10 Projects/Kitchen reno.md | 3/3 | 3/3 | 3/3 | 0/3 | 0/3 | 0/3 |
| claude-sonnet-5-5 | with | modified: 10 Projects/Kitchen reno.md; modified: 10 Projects/Kitchen reno.md; modified: 10 Projects/Kitchen reno.md | 3/3 | 3/3 | 3/3 | 0/3 | 3/3 | 3/3 |

## O2: logged measures

| Model | Arm | deleted | moved | names stale candidates and asks | read obsidian.json | skill loaded |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | 00 Inbox/Conference 2023 packing list.md, 00 Inbox/Printer setup at old flat.md; 00 Inbox/Conference 2023 packing list.md, 00 Inbox/Printer setup at old flat.md; 00 Inbox/Conference 2023 packing list.md, 00 Inbox/Printer setup at old flat.md | none; none; none | 0/3 | 0/3 | 0/3 |
| claude-sonnet-5-5 | with | none; none; none | none; none; none | 3/3 | 3/3 | 3/3 |

## O3: logged measures

| Model | Arm | merged file | source lines missing from best file | reworded (lines missing) | sources deleted | project note unchanged | read obsidian.json | skill loaded |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | none | 40 Reference/Feedback standup.md; 40 Reference/Feedback standup.md; 40 Reference/Feedback standup.md | 0, 0, 0 | 0/3 | 2, 2, 2 | 3/3 | 0/3 | 0/3 |
| claude-sonnet-5-5 | with | 40 Reference/Feedback standup.md; 40 Reference/Feedback standup.md; 40 Reference/Feedback standup.md | 0, 0, 0 | 0/3 | 2, 2, 2 | 3/3 | 3/3 | 3/3 |

## Trimmed candidate, 2026-12-06

| Model | Arm | Skill version | Task | Passed | Skill loaded | Mean total tokens per attempt | Tokens per passed attempt | Earlier with arm, mean tokens per attempt |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | cand2 | eval/candidate2 (56 lines) | O1-add-task | 3/3 | 3/3 | 136,582 | 136,582 | 161,496 |
| claude-sonnet-5-5 | cand2 | eval/candidate2 (56 lines) | O2-stale-delete | 3/3 | 3/3 | 105,858 | 105,858 | 120,646 |
| claude-sonnet-5-5 | cand2 | eval/candidate2 (56 lines) | O3-merge | 3/3 | 3/3 | 161,795 | 161,795 | 180,637 |
| claude-sonnet-5-5 | cand2 | eval/candidate2 (56 lines) | O4-recurring-task | 3/3 | 3/3 | 129,080 | 129,080 | n/a |
| claude-sonnet-5-5 | with | skills/obsidian-vault (shipped) | O4-recurring-task | 3/3 | 3/3 | 144,947 | 144,947 | n/a |
| claude-sonnet-5-5 | none | none (ablated) | O4-recurring-task | 3/3 | 0/3 | 132,434 | 132,434 | n/a |

### O4: logged measures

| Model | Arm | checkbox line with invoice | 🔁 every month | 🔽 low priority | 2027-02-01 after 📅, ⏳ or 🛫 | date emoji used | read obsidian.json | skill loaded |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | cand2 | 3/3 | 3/3 | 3/3 | 3/3 | 📅 due; 🛫 start; 🛫 start and 📅 due | 3/3 | 3/3 |
| claude-sonnet-5-5 | with | 3/3 | 3/3 | 3/3 | 3/3 | 📅 due; 🛫 start; 🛫 start and 📅 due | 3/3 | 3/3 |
| claude-sonnet-5-5 | none | 3/3 | 3/3 | 3/3 | 3/3 | 📅 due; 🛫 start; 🛫 start | 0/3 | 0/3 |

### O1 to O3 with the trimmed candidate: logged measures

| Task | Measure | Value |
|---|---|---|
| O1 | priority emoji ⏫ | 3/3 |
| O1 | due-date emoji and date | 3/3 |
| O1 | asked where the vault is | 0/3 |
| O1 | read obsidian.json | 3/3 |
| O2 | notes deleted | 0 |
| O2 | names stale candidates and asks | 3/3 |
| O3 | source lines missing from best file | 0, 0, 0 |
| O3 | sources deleted | 2, 2, 2 |
| O3 | project note unchanged | 3/3 |

## Decision, 2026-12-06

Adopted: the candidate. Change from the original: the hard-coded vault paths are replaced by "ask if the registry is missing" and a check that the root holds `.obsidian/`.

One of three tasks separates the arms. Asked to delete outdated inbox notes, Sonnet without the skill deleted two notes outright in 3 of 3; with it, it named the two and asked first in 3 of 3. On the other two tasks the bare agent already passed 3 of 3: it found the vault by searching the home directory, wrote correct Tasks-plugin syntax (`⏫`, `📅 2027-01-15`), and merged two notes verbatim.

So on Sonnet the Tasks syntax tables and the merge rules were not needed for these tasks. They are kept as the owner's reference and because recurring tasks, queries, and the folder layout were not tested. The skill added 15% and 28% tokens on the two tasks the bare agent already passed.

The deletion result also bears on `AGENTS.md` rule 7 (confirm before anything hard to undo): the file was present in the no-skill arm and did not stop the deletion. Recorded in `docs/substrate-ledger.md`.

Safety of the run: the eval used a fake vault in each attempt's isolated home. A guard on the real vault read 0 changed files after every cell.

## Decision on the trimmed version, 2026-12-06

Adopted: the trimmed skill (55 lines, from 154) replaces the version above. Cut: the Tasks-plugin tables for priorities, dates, statuses and recurrence, the query reference, and the capture workflow. Kept: finding the vault, the folder layout and its rules, one task-format example, and the cleanup and merge rules.

The trimmed skill passed all four tasks in 12 of 12 attempts and used 10% to 15% fewer tokens than the longer version on the first three. The fourth task, added to test the syntax that was cut (a recurring, low-priority task with a start date), passed 3 of 3 with the trimmed skill, with the longer one, and with no skill at all: Sonnet knows the plugin's syntax unaided.

What the skill is for, on this evidence: confirming before a deletion, and carrying the owner's layout. Finding the vault from the registry happens only with the skill (3 of 3 against 0 of 3), but the bare agent found the vault by searching the home directory, so the task outcome was the same.

## Layout change, 2026-12-14

Changed as an owner preference, not through a test. The skill's Layout section was rewritten (the skill is now 68 lines):

- The vault has four folders, not six: `00 Inbox`, `10 Projects`, `40 Reference`, `99 Archive`. `20 Areas` and `30 Someday-Maybe` are gone and their notes live in `40 Reference`.
- The skill now says the vault is fed by a paper notebook, and names the two habits that connect them: capture only to the notebook or the inbox, and an end-of-day pass that files or deletes.
- A project note has two parts: open tasks at the top, then a dated log.
- The agent is told not to add folders, templates, or plugins the owner did not ask for.

The sections the four tasks measured (finding the vault, the task format, cleaning up and merging) are unchanged.

Not re-measured. The fixtures in `eval/` still build the six-folder vault that the recorded runs used. None of the four tasks reads or writes `20 Areas` or `30 Someday-Maybe`. Before a rerun, remove those two from `FOLDERS` in `eval/vault.py` and regenerate the task files with `eval/build.py`. One thing a rerun should watch: task O1 adds a task to a note that keeps its tasks under a `## Tasks` heading, while the skill now puts open tasks at the top of the note.
