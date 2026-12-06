# The KV cache in transformer inference

## The problem

A decoder-only transformer generates text one token at a time. To produce the next token, each attention layer compares the latest token's **query** vector with the **key** vectors of every token so far, and takes a weighted sum of their **value** vectors. Without caching, each step recomputes keys and values for the whole sequence. This work is wasted: under causal masking, a token's key and value depend only on that token and earlier ones, so they never change.

## The fix

The KV cache stores each layer's keys and values once they are computed. Inference runs in two phases:

1. **Prefill.** The model processes the whole prompt in parallel and fills the cache.
2. **Decode.** For each new token, the model computes Q, K, and V for that token alone, appends its K and V to the cache, and attends over everything cached.

The projections and MLP now cost the same at every step. Attention still grows linearly with context, since the new query reads every cached key.

## The cost

The cache trades compute for memory. Its size is roughly

2 (K and V) × layers × KV heads × head dimension × sequence length × batch size × bytes per element.

With long contexts or large batches, the cache can outgrow the model weights, and reading it at every step makes memory bandwidth the bottleneck. Mitigations include grouped-query and multi-query attention (fewer KV heads), cache quantization, and paged allocation (vLLM's PagedAttention).
