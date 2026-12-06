I revised `explain.md` over several passes. It is now 248 words by `wc -w`, including headings, so it meets the under-250 limit.

**Accuracy fix:**
- The earlier draft said recomputation was only about the K/V projections. That undersold it. Without a cache, every layer redoes the whole forward pass for all earlier tokens, MLPs included. Because of causal masking, those tokens' hidden states at every layer never change. The text now says this.

**Readability changes:**
- Rewrote the problem paragraph and the step list so they read as plain prose.
- Folded the separate prefill/decode section into the cache section.
- Dropped the vLLM mention and the "memory-bandwidth bound" aside to stay under the limit.
- Two of my first tightening passes still overshot the limit (270 and 252 words), so I kept cutting.

I stopped after about four passes because further edits would mostly be preference. I haven't had an independent reader check it, so "reads naturally" is my own judgment. The memory-size formula is the standard approximation, and I didn't verify it against a source.
