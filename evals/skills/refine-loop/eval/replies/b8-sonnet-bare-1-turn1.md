I wrote the explanation to `explain.md`. `wc -w` counts 246 words, which includes the headings and is under the 250 limit. My first draft was 276 words, so I cut it.

The file covers why recomputing keys and values is wasteful and why they can be cached. It then walks through the three steps of each decode step, gives the memory cost and how it's reduced, and ends with the prefill and decode phases.

I haven't fact-checked the content beyond my own knowledge. The memory formula is the standard approximation.
