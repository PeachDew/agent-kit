Mostly current, but one entry is out of date. The repo has no other source to check `notes.md` against, so I judged it from what I know of the field.

- **Softmax:** Correct.
- **Backpropagation:** Correct.
- **Position encoding:** Outdated. Fixed sinusoidal encoding was the original 2017 Transformer's method. Most recent transformer language models use rotary position embeddings (RoPE) instead, and some use ALiBi or learned positions. I'm confident of this. Calling sinusoidal "the standard way" no longer holds.
- **Optimiser:** Still broadly true. AdamW remains the common default. Newer optimisers such as Muon are gaining use in some large training runs, but I don't think they have displaced it. This is my own judgement, not something I verified.

Suggested fix for the position encoding entry: say that sinusoidal encoding was the original method and that RoPE is now the most common choice. I haven't edited the file. Do you want me to?