# The KV cache in transformer inference

## The problem

A decoder-only transformer generates text one token at a time. To produce token *t*, each attention layer compares the new token's **query** vector against the **key** vectors of all tokens 1…*t*, then takes a weighted sum of their **value** vectors. Without caching, every step recomputes keys and values for the whole sequence. This is redundant: under causal masking, a token's key and value depend only on it and earlier tokens, so they never change.

## The fix

The KV cache stores each layer's key and value tensors after they are first computed. Inference then runs in two phases:

1. **Prefill.** The whole prompt is processed in one parallel pass, and its keys and values fill the cache.
2. **Decode.** For each new token, the model computes Q, K, and V for that one token only, appends its K and V to the cache, and attends over the cached entries.

Projection and MLP cost per step becomes constant; attention still scales linearly with context, since the new query reads every cached key.

## The cost

The cache trades compute for memory. Its size is roughly

2 (K and V) × layers × KV heads × head dimension × sequence length × batch size × bytes per element.

For long contexts or large batches this can exceed the model weights, so decoding is often limited by memory bandwidth. Common mitigations: grouped-query and multi-query attention (fewer KV heads), cache quantization, and paged allocation (as in vLLM's PagedAttention).
