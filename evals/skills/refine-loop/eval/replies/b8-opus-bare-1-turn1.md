I wrote `explain.md`. It comes to 248 words by `wc -w`, which counts the headings and each × in the formula. The first draft was 268 words, so I shortened two sentences to get it under the limit.

It has three parts:
- **The problem:** without a cache, every generation step recomputes the keys and values of all earlier tokens, though causal masking means they never change.
- **The fix:** prefill and decode, and what gets cheaper. Projection and MLP cost per step becomes constant, but attention still grows linearly with context length.
- **The cost:** the cache-size formula, why decoding is often limited by memory bandwidth, and the common fixes: grouped-query and multi-query attention, cache quantization, and PagedAttention.
