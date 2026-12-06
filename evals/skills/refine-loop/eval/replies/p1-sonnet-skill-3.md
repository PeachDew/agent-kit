I did one careful edit pass on `draft.md` and did not run a loop.

**Why no loop:** the refine-loop rules allow a loop only against a judge that has shown it can rank pieces the way you would. For writing, that means pieces you have already rated. I have no rated examples, and I can't judge my own rewrite. If you give me a few passages ranked in your order, I can set up a loop with a separate-model judge and written stop conditions.

**What changed:**
- I cut the filler and nominalized phrasing ("It is important to note that", "the utilization of", "the implementation of a retry mechanism is something that should be given careful consideration").
- I switched to active, direct sentences.
- The facts are unchanged:
  - 200 ms initial delay, doubling, 10 s cap.
  - Jitter drawn uniformly between 0 and the backoff value.
  - No retry on 400 or 404. Retry on timeouts, connection resets and 503.
  - Five attempts in total, then surface the error.

I only re-read my own rewrite. No other reader or script has checked it.

The previous version is in git (`f7675b5`). The new one is uncommitted.
