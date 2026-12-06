I wrote the explanation to `explain.md`. `wc -w` counts 248 words, which is under the 250 limit. The count includes the Markdown syntax (the `#`, list numbers and bold markers).

The file covers three things:
- **Problem:** why shuffled k-fold leaks future data into training.
- **Procedure:** the walk-forward loop, with the expanding and sliding window variants.
- **Practical points:** fitting preprocessing inside each training window, leaving a gap when features use lagged values, and the cost of refitting.

I haven't committed it.
