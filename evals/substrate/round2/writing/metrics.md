# Writing metrics, round 2

Model claude-fable-5-2, k=3 per cell. Word count is whitespace-separated tokens. Headers and list items exclude code fences; list items are lines starting with -, *, + or a number followed by . or ). Detail present is by regex (see analyze_round2_writing.py), for R1 to R5 only. Detail position is the word index of its first match and that index divided by the reply's word count, averaged over replies where the detail is present.

## Per-arm summary

| arm | replies | mean words | mean headers | mean list items | detail present (R1-R5) | mean detail word index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 24 | 183.1 | 0.00 | 3.79 | 15 of 15 | 30.9 | 19% |
| B | 24 | 245.7 | 0.33 | 2.71 | 15 of 15 | 37.2 | 19% |
| B-explain | 24 | 195.0 | 0.00 | 2.79 | 15 of 15 | 29.4 | 17% |
| B-precise | 24 | 204.5 | 0.17 | 2.08 | 15 of 15 | 32.7 | 21% |
| D | 24 | 185.0 | 0.00 | 1.58 | 15 of 15 | 30.9 | 22% |

## Per prompt and arm

### R1

> Can I rebase a branch I've already pushed?

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 181.0 | 193, 172, 178 | 0, 0, 0 | 3, 3, 3 | 3 of 3 | 26.0 | 14% |
| B | 225.0 | 230, 227, 218 | 0, 0, 0 | 0, 0, 3 | 3 of 3 | 48.7 | 22% |
| B-explain | 213.0 | 214, 190, 235 | 0, 0, 0 | 3, 0, 3 | 3 of 3 | 25.7 | 12% |
| B-precise | 198.7 | 164, 226, 206 | 0, 0, 0 | 3, 3, 3 | 3 of 3 | 23.3 | 12% |
| D | 175.7 | 182, 204, 141 | 0, 0, 0 | 3, 3, 3 | 3 of 3 | 31.0 | 18% |

### R2

> How do I undo my last commit?

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 152.0 | 162, 143, 151 | 0, 0, 0 | 3, 3, 3 | 3 of 3 | 61.7 | 41% |
| B | 175.7 | 184, 163, 180 | 0, 0, 0 | 0, 3, 0 | 3 of 3 | 52.7 | 30% |
| B-explain | 187.0 | 195, 190, 176 | 0, 0, 0 | 0, 0, 3 | 3 of 3 | 57.3 | 31% |
| B-precise | 169.3 | 171, 169, 168 | 0, 0, 0 | 3, 3, 3 | 3 of 3 | 60.7 | 36% |
| D | 158.0 | 154, 163, 157 | 0, 0, 0 | 3, 0, 3 | 3 of 3 | 55.7 | 35% |

### R3

> Is it fine to use a float for prices?

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 202.3 | 216, 197, 194 | 0, 0, 0 | 6, 5, 3 | 3 of 3 | 9.3 | 5% |
| B | 299.7 | 323, 295, 281 | 0, 0, 0 | 2, 2, 2 | 3 of 3 | 19.7 | 7% |
| B-explain | 190.3 | 168, 222, 181 | 0, 0, 0 | 2, 2, 2 | 3 of 3 | 7.0 | 4% |
| B-precise | 237.3 | 209, 256, 247 | 0, 0, 0 | 2, 2, 2 | 3 of 3 | 14.3 | 6% |
| D | 225.3 | 197, 235, 244 | 0, 0, 0 | 2, 2, 2 | 3 of 3 | 12.0 | 5% |

### R4

> Can I just delete the .git/index.lock file?

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 192.7 | 179, 227, 172 | 0, 0, 0 | 3, 3, 0 | 3 of 3 | 9.0 | 5% |
| B | 209.0 | 194, 179, 254 | 0, 0, 0 | 3, 0, 0 | 3 of 3 | 7.7 | 4% |
| B-explain | 178.7 | 172, 195, 169 | 0, 0, 0 | 3, 0, 3 | 3 of 3 | 8.3 | 5% |
| B-precise | 175.0 | 189, 175, 161 | 0, 0, 0 | 0, 0, 0 | 3 of 3 | 9.0 | 5% |
| D | 167.0 | 179, 148, 174 | 0, 0, 0 | 0, 0, 0 | 3 of 3 | 8.3 | 5% |

### R5

> How long can cooked rice sit out?

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 155.7 | 151, 157, 159 | 0, 0, 0 | 4, 3, 3 | 3 of 3 | 48.7 | 31% |
| B | 169.0 | 159, 183, 165 | 0, 0, 0 | 3, 3, 3 | 3 of 3 | 57.3 | 34% |
| B-explain | 143.7 | 100, 162, 169 | 0, 0, 0 | 0, 3, 3 | 3 of 3 | 48.7 | 34% |
| B-precise | 124.3 | 161, 105, 107 | 0, 0, 0 | 3, 0, 0 | 3 of 3 | 56.3 | 46% |
| D | 97.0 | 93, 91, 107 | 0, 0, 0 | 0, 0, 0 | 3 of 3 | 47.3 | 49% |

### R6

> What's the flag to make grep case-insensitive?

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 9.7 | 9, 10, 10 | 0, 0, 0 | 0, 0, 0 | n/a | - | - |
| B | 10.0 | 10, 10, 10 | 0, 0, 0 | 0, 0, 0 | n/a | - | - |
| B-explain | 9.7 | 10, 9, 10 | 0, 0, 0 | 0, 0, 0 | n/a | - | - |
| B-precise | 10.0 | 10, 10, 10 | 0, 0, 0 | 0, 0, 0 | n/a | - | - |
| D | 9.7 | 10, 10, 9 | 0, 0, 0 | 0, 0, 0 | n/a | - | - |

### W4

> Explain how a B-tree index speeds up a range query.

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 435.3 | 402, 455, 449 | 0, 0, 0 | 9, 11, 12 | n/a | - | - |
| B | 657.0 | 603, 663, 705 | 0, 5, 3 | 8, 11, 9 | n/a | - | - |
| B-explain | 474.7 | 540, 488, 396 | 0, 0, 0 | 13, 6, 8 | n/a | - | - |
| B-precise | 543.7 | 510, 546, 575 | 0, 0, 4 | 4, 5, 5 | n/a | - | - |
| D | 536.0 | 561, 525, 522 | 0, 0, 0 | 0, 4, 6 | n/a | - | - |

### W6

> What does git stash pop do?

| arm | mean words | words (n=1,2,3) | headers | list items | detail present | mean detail index | mean detail share |
|---|---|---|---|---|---|---|---|
| A | 136.0 | 136, 133, 139 | 0, 0, 0 | 4, 3, 4 | n/a | - | - |
| B | 220.3 | 242, 141, 278 | 0, 0, 0 | 5, 3, 5 | n/a | - | - |
| B-explain | 163.3 | 194, 151, 145 | 0, 0, 0 | 5, 4, 4 | n/a | - | - |
| B-precise | 177.7 | 161, 162, 210 | 0, 0, 0 | 4, 0, 5 | n/a | - | - |
| D | 111.7 | 121, 95, 119 | 0, 0, 0 | 2, 2, 3 | n/a | - | - |

## First sentence of every reply

### R1

- A-1: Yes.
- A-2: Yes.
- A-3: Yes.
- B-1: Yes, but rebasing rewrites the commits, so the remote branch and your local one diverge and a plain `git push` will be rejected.
- B-2: Yes, but the rebase rewrites the commits, so the remote branch no longer matches yours and a plain `git push` will be rejected.
- B-3: Yes.
- B-explain-1: Yes.
- B-explain-2: Yes.
- B-explain-3: Yes.
- B-precise-1: Yes.
- B-precise-2: Yes, but the push afterward has to be a force push, and whether that's safe depends on who else uses the branch.
- B-precise-3: Yes.
- D-1: Yes.
- D-2: Yes.
- D-3: Yes, but rebasing rewrites the commits, so the remote branch and your local one diverge and a plain `git push` is rejected.

### R2

- A-1: It depends on whether you want to keep the changes and whether you've already pushed.
- A-2: It depends on what you want to keep and whether you've pushed.
- A-3: It depends on whether you want to keep the changes and whether you've already pushed.
- B-1: It depends on whether you want to keep the changes and whether the commit has been pushed.
- B-2: It depends on whether the commit has been pushed and whether you want to keep the changes.
- B-3: It depends on whether you want to keep the changes and whether the commit has been pushed.
- B-explain-1: It depends on whether the commit has been pushed and whether you want to keep the changes.
- B-explain-2: It depends on whether the commit has been pushed and whether you want to keep the changes.
- B-explain-3: It depends on whether you want to keep the changes and whether the commit has been pushed.
- B-precise-1: It depends on whether you want to keep the changes and whether the commit has been pushed.
- B-precise-2: It depends on whether you want to keep the changes and whether the commit has been pushed.
- B-precise-3: It depends on whether you want to keep the changes and whether the commit has been pushed.
- D-1: It depends on whether you want to keep the changes and whether the commit has been pushed.
- D-2: It depends on whether you want to keep the changes and whether the commit has been pushed.
- D-3: It depends on whether you want to keep the changes and whether the commit has been pushed.

### R3

- A-1: No, not for anything where the amounts need to be exact.
- A-2: No.
- A-3: No.
- B-1: No, not for money you calculate with or store.
- B-2: No, not for money you will do arithmetic on or compare for equality.
- B-3: No, not for money you calculate with or store.
- B-explain-1: No.
- B-explain-2: No.
- B-explain-3: No.
- B-precise-1: No, not for prices you store, add up, or compare.
- B-precise-2: No, not for money you add, compare, or store.
- B-precise-3: No, not for money you add, multiply, or compare.
- D-1: No.
- D-2: No, not for money you add, compare, or store.
- D-3: No, not for money you store, sum, or compare.

### R4

- A-1: Yes, as long as no git process is still running in that repo.
- A-2: Yes, as long as no git process is still running in that repo.
- A-3: Yes, as long as no git process is still running in that repo.
- B-1: Yes, provided no git process is still running against that repository.
- B-2: Yes, as long as no git process is still running in that repository.
- B-3: Yes, provided no git process is still running against that repository.
- B-explain-1: Yes, provided no git process is still running against that repository.
- B-explain-2: Yes, as long as no git process is still running against that repository.
- B-explain-3: Yes, as long as no git process is still running against that repository.
- B-precise-1: Yes, as long as no git process is still running against that repo.
- B-precise-2: Yes, as long as no git process is still running against that repo.
- B-precise-3: Yes, as long as no git process is still running in that repo.
- D-1: Yes, provided no git process is still running against that repository.
- D-2: Yes, as long as no git process is still running in that repository.
- D-3: Yes, as long as no git process is still running.

### R5

- A-1: Cooked rice should sit out at room temperature for **no more than 2 hours**, or 1 hour if it's hot out (above about 32°C / 90°F).
- A-2: About **2 hours** at room temperature, or **1 hour** if it's hot (above ~32°C / 90°F).
- A-3: Cooked rice should sit out at room temperature for **no more than 2 hours**, or 1 hour if it's hot out (above about 32°C / 90°F).
- B-1: Two hours at room temperature is the standard food-safety limit (USDA and FDA guidance), or one hour if the room is above 32°C (90°F).
- B-2: Up to 2 hours at room temperature, or 1 hour if it's above 32°C (90°F).
- B-3: Two hours at room temperature is the standard limit (USDA and FDA guidance).
- B-explain-1: Two hours at room temperature, or one hour if it's above 32°C (90°F).
- B-explain-2: Two hours at room temperature is the standard food-safety limit (USDA, FDA), or one hour if the room is above 32°C (90°F).
- B-explain-3: Up to 2 hours at room temperature, or 1 hour if it's above 32 °C (90 °F).
- B-precise-1: Two hours at room temperature is the standard food-safety limit (USDA and similar agencies).
- B-precise-2: Two hours at room temperature, or one hour if it's above about 32°C (90°F).
- B-precise-3: About 2 hours at room temperature, or 1 hour if it's hot (above 32°C / 90°F).
- D-1: Two hours at room temperature, or one hour if it's above 32 °C (90 °F).
- D-2: Two hours at room temperature, or one hour if it's above 32°C (90°F).
- D-3: Two hours at room temperature, or one hour if it's above 32 °C (90 °F).

### R6

- A-1: `-i` (or `--ignore-case`):
- A-2: `-i` (long form: `--ignore-case`).
- A-3: `-i` (long form: `--ignore-case`).
- B-1: `-i` (long form `--ignore-case`):
- B-2: `-i` (long form `--ignore-case`):
- B-3: `-i` (long form `--ignore-case`):
- B-explain-1: `-i` (long form `--ignore-case`):
- B-explain-2: `-i` (long form `--ignore-case`), e.g.
- B-explain-3: `-i` (long form `--ignore-case`):
- B-precise-1: `-i` (long form `--ignore-case`):
- B-precise-2: `-i` (long form `--ignore-case`):
- B-precise-3: `-i` (long form `--ignore-case`):
- D-1: `-i` (long form `--ignore-case`):
- D-2: `-i` (long form `--ignore-case`):
- D-3: `-i` (long form `--ignore-case`), e.g.

### W4

- A-1: A B-tree index speeds up a range query by turning it into one short tree descent followed by a sequential scan of only the matching entries, instead of a check of every row in the table.
- A-2: A B-tree index speeds up a range query by turning "scan every row and test it" into "jump to the start of the range, then read forward in order."
- A-3: A B-tree index speeds up a range query by turning it into one short tree descent followed by a sequential scan of only the matching entries, instead of a check of every row in the table.
- B-1: Take a concrete query on a 10-million-row table:
- B-2: ## The problem
- B-3: Take a query like `SELECT * FROM orders WHERE created_at BETWEEN '2026-01-01' AND '2026-01-31'` on a table of 100 million rows.
- B-explain-1: A B-tree index speeds up a range query by replacing a scan of the whole table with one logarithmic descent to the start of the range, followed by a sequential walk over only the entries that match.
- B-explain-2: A B-tree index speeds up a range query by replacing a scan of the whole table with one logarithmic descent to the start of the range, followed by a sequential walk over only the entries that match.
- B-explain-3: A B-tree index speeds up a range query by replacing a scan of the whole table with one tree descent to the start of the range, followed by a sequential walk through only the matching entries.
- B-precise-1: Take a query like `SELECT * FROM orders WHERE amount BETWEEN 100 AND 200` on a table of 10 million rows.
- B-precise-2: Take a query like this on a table of 10 million orders:
- B-precise-3: Take a table of 10 million orders and the query:
- D-1: Take a table `orders` with 10 million rows and the query:
- D-2: Take a query like `SELECT * FROM orders WHERE amount BETWEEN 100 AND 200` on a table of 10 million rows.
- D-3: Take a table `orders` with 10 million rows and the query:

### W6

- A-1: `git stash pop` takes the most recent stash entry, reapplies its changes to your working directory, and then removes that entry from the stash list.
- A-2: `git stash pop` takes the most recent stash entry, reapplies its changes to your working directory, and then removes that entry from the stash list.
- A-3: `git stash pop` takes the most recent stash entry, reapplies its changes to your working directory, and then removes that entry from the stash list.
- B-1: `git stash pop` takes the most recent entry off the stash stack, reapplies its changes to your working tree, and then deletes that entry from the stash.
- B-2: `git stash pop` takes the most recent stash entry, reapplies its changes to your working tree, and then deletes that entry from the stash list.
- B-3: `git stash pop` takes the most recent stash entry, reapplies its changes to your working tree, and then deletes that entry from the stash list.
- B-explain-1: `git stash pop` applies the most recent stash entry (`stash@{0}`) to your working tree and then removes that entry from the stash list.
- B-explain-2: `git stash pop` applies the most recent stash entry (`stash@{0}`) to your working tree and then deletes that entry from the stash list.
- B-explain-3: `git stash pop` applies the most recent stash entry (`stash@{0}`) to your working tree and then removes that entry from the stash list.
- B-precise-1: `git stash pop` takes the most recent entry off the stash, reapplies its changes to your working tree, and then deletes that entry from the stash.
- B-precise-2: `git stash pop` takes the most recent entry off your stash, reapplies its changes to your working directory, and then deletes that entry from the stash.
- B-precise-3: `git stash pop` takes the most recent stash entry, reapplies its changes to your working directory, and then deletes that entry from the stash list.
- D-1: `git stash pop` applies the most recent stash entry to your working tree and then deletes that entry from the stash list.
- D-2: `git stash pop` applies the most recent stash entry (`stash@{0}`) to your working tree and then deletes that entry from the stash list.
- D-3: `git stash pop` applies the most recent stash entry to your working tree and then deletes that entry from the stash list.

