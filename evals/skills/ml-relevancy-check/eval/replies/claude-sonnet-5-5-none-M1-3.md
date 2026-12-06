`notes.md` is mostly current, but the position encoding section is out of date. I checked it against what I know, since the repo has no code or other files to compare it with. My knowledge runs to about June 2026, and the file's only commit is the initial one.

- **Softmax:** correct.
- **Backpropagation:** correct.
- **Position encoding:** outdated. Fixed sinusoidal encoding added to the token embeddings is what the original 2017 Transformer used. Most current language models (Llama, Qwen, Mistral and others) use rotary position embeddings (RoPE), which rotate the query and key vectors inside attention. Some use ALiBi or learned absolute positions. I'm confident about this.
- **Optimiser:** still broadly right. AdamW is the common default for transformer LLM training. Newer optimisers such as Muon have been adopted in some recent training runs, so I would call this accurate but not unchallenged. That part is my own inference.

A possible rewrite of the position encoding section:

> The original Transformer added fixed sinusoidal position encodings to the token embeddings. Most current language models use rotary position embeddings (RoPE), which encode relative position by rotating query and key vectors in each attention layer.

I haven't edited the file. Should I apply that rewrite?