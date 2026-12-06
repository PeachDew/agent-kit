`notes.md` was partly out of date. I added two callouts and changed no original text (10 lines inserted).

- **Position encoding (warning):** The note's claim is superseded. Rotary Position Embedding (RoPE) is now the dominant scheme in LLMs such as Llama, Qwen and Mistral. Sinusoidal encoding is mostly historical. The reports of partial RoPE and NoPE/RoPE hybrids come from blogs, so I marked them unverified.
- **Optimiser (info):** AdamW is still the standard default. Muon is gaining ground in large-scale pretraining, with AdamW kept for the other parameters. The report that DeepSeek-V4 adopted it comes from secondary summaries, and the benchmark evidence is contested.

Run summary: 4 points, 2 checked, 2 annotated, 2 skipped as evergreen (softmax, backpropagation), 0 unresolved. I ran one search per checked point.

Sources:
- [Raschka, Understanding positional embeddings](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)
- [Benchmarking Optimizers](https://arxiv.org/html/2509.01440v1)