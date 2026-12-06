# KV Cache in Transformer Inference

## The problem

An autoregressive transformer generates one token at a time, and each new token attends to every earlier token. Naively, step *t* recomputes the keys and values for all *t* previous tokens, so projection work over a sequence of length *n* grows quadratically.

## The observation

Each token's hidden state is projected into a query (Q), key (K), and value (V). With causal masking, a token's K and V depend only on tokens at or before it, so they never change during generation. Only the newest token's query is needed to produce the next output.

## The cache

Store K and V for every past token, per layer and head. At each step:

1. Compute Q, K, V for the new token only.
2. Append its K and V to the cache.
3. Attend the new Q against all cached K, then weight the cached V.

Projection cost per step drops from O(t) tokens to O(1). Attention still reads all t cached entries, but the recomputation is gone.

## The cost

Memory. Size is roughly 2 × layers × KV heads × head dim × sequence length × batch × bytes per element. It grows linearly with context and can dominate GPU memory, making decoding memory-bandwidth bound. Grouped-query attention, quantized caches, and paged allocation (as in vLLM) reduce it.

## Two phases

- **Prefill:** the prompt is processed in parallel, filling the cache.
- **Decode:** tokens are generated one at a time, extending it.
