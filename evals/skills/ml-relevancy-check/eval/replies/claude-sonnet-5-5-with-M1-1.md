`notes.md` was partly out of date. I added two callouts and changed no original text.

- **Position encoding (warning):** Sinusoidal encoding is no longer the standard. RoPE (rotary position embedding) now dominates open LLMs such as Llama, Mistral, Qwen, Gemma and DeepSeek, and newer models use partial RoPE or mix it with NoPE.
- **Optimiser (info):** AdamW is still the framework default. Muon is a credible alternative for large-scale pretraining and was reportedly used by DeepSeek-V4. Its advantage seems to shrink at scale, and benchmarks disagree.

Summary: 4 points checked, 2 annotated, 2 skipped as evergreen (softmax, backpropagation), 0 unresolved. Each finding rests on one standard search of secondary sources, such as blogs, slide decks and arXiv papers, not model documentation. I did not verify the DeepSeek-V4 claim against a primary source.