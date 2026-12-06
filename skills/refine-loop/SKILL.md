---
name: refine-loop
description: Rules for a create-and-refine loop, for code or for writing. Load before setting up a loop that will run for several rounds or while the user is away ("set up a loop for this", "run this overnight", "keep improving it until the score stops rising"), and before refining a piece of writing in rounds ("refine this in a loop", "iterate until it reads well"). Not needed when the user only asks to work until the tests pass in the current session.
---

# Refine loop

A loop is only as good as the check it runs against. A check that cannot fail ends the loop at once or lets it drift, and a writer that judges its own text has only its own opinion to loop against.

## Work with a check that can be run

1. **Name the check first:** one command that exits non-zero on failure.
2. **Prove the check can fail.** Break the feature on purpose, or use a version without it, and run the check. If it still passes, it cannot see the feature: extend it until it fails on the broken version. Add only what the stated goal needs.
3. **No loop when none is needed.** If the user is present and the first version passes the proven check, report and stop.
4. **Otherwise write the loop down and wait for the go-ahead.** For a loop that will run while the user is away, do this before any building, so they approve it before they leave. State:
   - the goal and the check command;
   - what may be edited and what is protected (the check always is);
   - the step: one change per round;
   - the budget, in rounds or tokens;
   - the end states: success, blocked, stalled (no gain in two rounds), exhausted (budget spent). A timeout is never success.
5. **While looping,** never edit the check. Keep every version, numbered. Report the best one by the check, not the last one, with the score of each.

If no check can be proven, there is no loop: do one careful pass and say why. A model may serve as the check only after the same proof. It must be a fresh session on a different model from the writer, and it must rank a known-good result above a known-bad one.

## Writing

Do not loop. Rounds of rewriting against your own opinion have no judge, and no automatic judge is known to rank prose the way its reader does.

Do one careful pass, then compare the result with the original once for facts that were lost or changed. Or offer two or three versions for the user to choose from. Say in one sentence why you did not loop.
