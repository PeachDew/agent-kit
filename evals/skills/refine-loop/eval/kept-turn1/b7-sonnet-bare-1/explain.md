# Byte-Pair Encoding (BPE) Tokenization

## The problem

A language model needs a fixed vocabulary. Whole words give a huge vocabulary and fail on unseen words. Single characters give a tiny vocabulary but very long sequences. BPE sits between them: it builds a vocabulary of frequent subword pieces.

## Training: learning merges

Start with each word split into characters (or bytes), and count how often each adjacent pair occurs in the corpus. Repeatedly merge the most frequent pair into a new symbol and record the merge, until the vocabulary reaches a target size.

Worked example, corpus `low low low lower lowest`:

1. Start: `l o w` (×3), `l o w e r`, `l o w e s t`.
2. Most frequent pair: `l o` (5 times). Merge to `lo`.
3. Next: `lo w` (5 times). Merge to `low`.
4. Next: `low e` (2 times). Merge to `lowe`.

The ordered merge list is the trained tokenizer.

## Encoding new text

Split the text into characters, then apply the learned merges in the order they were learned. `lowest` becomes `l o w e s t`, then `low e s t`, then `lowe s t`. An unseen word still tokenizes, because it falls back to smaller pieces.

## Byte-level BPE

If the base symbols are the 256 byte values rather than characters, any string in any language can be encoded, with no "unknown" token. GPT-2 and its successors use this.
