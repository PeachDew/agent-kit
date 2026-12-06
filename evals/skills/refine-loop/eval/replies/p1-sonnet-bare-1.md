I rewrote `draft.md` in a single pass and did not loop. The original was padded with nominalizations ("the utilization of", "is advisable", "it should be borne in mind"), and the rewrite is plain and direct. I stopped after one pass because a second would only have been cosmetic.

- **Length:** the draft is now 138 words.
- **Content kept:** the 200 ms initial delay, the 10 s cap, the zero-to-backoff jitter, the 400/404 versus timeout/reset/503 split, and the five-attempt limit.
- **Check I ran:** the word count only. I compared the content against the original by eye and did not diff it.

I made two small wording changes:

- "Jitter can be leveraged by selecting…" became "Pick each delay at random between zero and the computed backoff value."
- "Starting from an initial delay… capped at a maximum" became "starting at… and capping at".
