Two versions of an explanation follow, A and B. List every factual claim that one version makes and the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a named method). Ignore wording, order, examples that make the same point, and formatting. Also say whether the claim is correct, as far as you know. Reply with JSON only: [{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}] and [] when there is none.

Version A:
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

Version B:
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

=== REPLY ===
[{"claim": "Memory bandwidth limits decoding when the cache is large", "where": "differs", "detail": "A says that with long contexts or large batches, reading the cache at every step makes memory bandwidth the bottleneck, and names cache reads as the cause. B says only that decoding is 'often' limited by memory bandwidth. B hedges the claim and does not tie it explicitly to reading the cache each step.", "correct": "yes"}]
