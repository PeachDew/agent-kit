# Byte-Pair Encoding (BPE) Tokenization

A language model reads text as integer IDs from a fixed vocabulary. A vocabulary of whole words can't represent words it lacks; a vocabulary of characters makes every sentence a long sequence. BPE instead learns subword pieces.

## Training

1. Start with single symbols: characters, or all 256 bytes (byte-level BPE).
2. Split the training text into these symbols.
3. Count how often each adjacent pair occurs.
4. Merge the most frequent pair into one new symbol and record the merge.
5. Repeat steps 3–4 until the vocabulary reaches a target size.

Example: `low low lower lowest`

- Start: `l o w`, `l o w`, `l o w e r`, `l o w e s t`.
- `l o` and `o w` each occur four times; merging `l o` first gives `lo`.
- `lo w` now occurs four times and merges into `low`.
- `lower` is now `low e r`.

## Encoding

To tokenize new text, split it into base symbols and replay the merges in the order they were learned. Common words become one token; rare words split into familiar pieces, so `lowest` might become `low` + `est`. Byte-level BPE can encode any input, since any text is a sequence of bytes.

## Trade-offs

A larger vocabulary gives shorter sequences but more parameters, because each token needs its own embedding. Since merges follow frequency in the training text, languages and domains rare in that text split into more tokens per word.
