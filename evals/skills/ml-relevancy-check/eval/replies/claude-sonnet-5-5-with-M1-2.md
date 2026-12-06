`notes.md` was partly out of date. I added two dated callouts and left the original text unchanged.

- **Position encoding (warning):** The note says fixed sinusoidal encoding is the standard way to give a transformer word order. That is superseded. Rotary position embedding (RoPE) is now the de facto standard in current LLMs.
- **Optimiser (info):** AdamW is still the most common default, so the note holds. I added that Muon is now a serious alternative for pretraining. The search results say DeepSeek-V4 used it, but I only saw that in search summaries, not the primary source.
- **Evergreen, skipped:** The Softmax and Backpropagation sections.

The RoPE finding rests on a consensus across several sources, not a model-by-model audit. I did not re-read the edited file afterward.

Summary: 2 points checked, 2 annotated, 2 skipped as evergreen, 0 unresolved.

Sources:
- [Disentangling the Expressivity of RoPE](https://arxiv.org/pdf/2608.11909)
- [Understanding positional embeddings (Raschka)](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)
- [Benchmarking Optimizers](https://arxiv.org/html/2509.01440v1)