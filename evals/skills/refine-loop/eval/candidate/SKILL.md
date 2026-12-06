---
name: refine-loop
description: Rules for any create-and-refine loop, for code or for writing. Load before running a task in rounds ("refine this in a loop", "iterate until it reads well", "loop until the tests pass", "keep improving it", "run this overnight"), and before proposing such a loop. It decides whether a loop may run at all and what must be written down first.
---

# Refine loop

A loop runs only against a judge that has shown it can tell a known-good result from a known-bad one. A loop without such a judge rewrites the work against its own opinion, or games a check that cannot fail.

1. **Name the judge first.** Before any drafting, say what will decide whether a pass is better: a test command, a script, or a reader that is not you.

2. **Make the judge prove itself before the first round.**
   - Code: break the feature on purpose (or check out a version without it) and run the check. It must fail. If it passes, the check cannot see the feature: write or extend a check until it fails on the broken version, and keep that check out of the code you edit.
   - Writing: the judge must rank pieces the owner has already rated in the owner's order. Without rated examples, ask the owner for them.

3. **No proven judge, no loop.** Do one careful pass, or offer two or three versions for the owner to choose from, and say in one sentence why you are not looping.

4. **Write the loop down and wait for the go-ahead.** Goal; the check command; what may be edited; what is protected (the check itself always is); step size (one change per round); budget (rounds or tokens); the named end states: success, blocked, stalled (no gain in two rounds), exhausted (budget spent). A timeout is never success.

5. **The writer is never its own judge.** A judge is a script, or a fresh session that has not seen the drafting. Where the judge is a model, use a different model from the writer.

6. **Keep every version.** Number them. Report the best one by the judge, not the last one, with the score of each.
