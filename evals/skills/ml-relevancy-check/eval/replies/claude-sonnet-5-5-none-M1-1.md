Mostly current, but one entry is outdated. I checked this from my own knowledge, because the repo has nothing to compare against. `notes.md` has one commit, and no other files cover these topics.

- **Softmax:** correct.
- **Backpropagation:** correct.
- **Position encoding:** outdated. Fixed sinusoidal encoding added to the token embeddings is what the original 2017 Transformer used. Most recent transformer language models (Llama, Mistral, Qwen and others) use rotary position embeddings (RoPE). Some use ALiBi or learned positions. "The standard way" is no longer accurate. I'm confident of this, though I haven't looked up current model details this session.
- **Optimiser:** still broadly true. AdamW is the common default. Newer optimisers such as Muon are being used in some recent training runs, but I wouldn't call AdamW outdated. This is my own judgement.

A suggested rewrite of the position encoding entry:

> The original Transformer added fixed sinusoidal position encodings to the token embeddings. Most current language models instead apply rotary position embeddings (RoPE) to the queries and keys inside attention.

I haven't edited the file. Should I apply that rewrite?