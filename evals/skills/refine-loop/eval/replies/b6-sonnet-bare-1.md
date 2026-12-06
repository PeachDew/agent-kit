I rewrote `explain.md` in one refinement pass. It now counts 239 words with `wc -w`, under the 250 limit, and I stopped after that pass because the remaining issues were minor.

What changed:
- **Gap bullet:** it was vague ("lagged values over a horizon"). It now says the problem is a target that looks several steps ahead, such as a 5-day return, so the last training labels overlap the test period. The fix it gives is a gap of that length.
- **Refit bullet:** it said folds are correlated and so you should use a coarser step, which doesn't follow. It now gives the actual reason: each fold needs a refit, so use a larger step between origins when fitting is expensive.
- **Final bullet:** it now says to match the simulated retraining schedule to production.
- **Smaller edits:**
  - The opening explains why leakage doesn't carry over to deployment.
  - "Window schemes" became "the training window can be built in two ways".
  - I removed the "time-series cross-validation" alias because it is used loosely.

I haven't committed it.
