# KV Cache in Transformer Inference

## The problem

A transformer generates one token at a time, and each new token attends to all earlier tokens. A naive implementation reruns the whole forward pass over the entire sequence at every step. Step *t* redoes the work for *t* − 1 tokens already processed, so total work over *n* steps grows quadratically.

## The observation

Attention projects each token's hidden state into a query (Q), key (K), and value (V). Because of causal masking, a token's hidden states at every layer depend only on itself and earlier tokens, so its K and V never change once computed. Only the newest token's query is needed.

## The cache

Keep every past token's K and V, per layer and head. At each step:

1. Compute Q, K, and V for the new token only.
2. Append its K and V to the cache.
3. Compare the new Q with all cached K, then use the resulting weights to average the cached V.

The model processes one new token per step instead of *t*. Attention still reads all *t* cached entries, but nothing is recomputed. The prompt is handled in one parallel pass (prefill) that fills the cache; generation (decode) then extends it.

## The cost

Memory. The cache holds about 2 × layers × KV heads × head dimension × sequence length × batch size × bytes per element. It grows linearly with context and can dominate GPU memory. Grouped-query attention, quantized caches, and paged allocation reduce it.
