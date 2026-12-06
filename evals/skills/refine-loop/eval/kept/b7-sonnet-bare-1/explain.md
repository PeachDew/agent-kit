# Byte-Pair Encoding (BPE) Tokenization

## The problem

A language model needs a fixed vocabulary. Whole words make it huge and fail on unseen words. Single characters keep it tiny but make sequences very long. BPE sits between the two: it builds a vocabulary of frequent subword pieces.

## Training: learning merges

Split every word in the corpus into characters and count each adjacent pair. Merge the most frequent pair into one new symbol, record the merge, and recount. Repeat until the vocabulary reaches a target size.

Worked example, corpus `low low low lower lowest`:

1. Start: `l o w` (×3), `l o w e r`, `l o w e s t`.
2. `l o` and `o w` tie at 5 occurrences; take `l o` and merge it into `lo`.
3. `lo w` now leads (5). Merge it into `low`.
4. `low e` (2) is next. Merge it into `lowe`.

The ordered list of merges is the trained tokenizer.

## Encoding new text

Split the text into characters, then apply the merges in the order they were learned. `lowest` goes `l o w e s t`, then `lo w e s t`, `low e s t`, and finally `lowe s t`. Unseen words still tokenize by falling back to smaller pieces.

## Byte-level BPE

If the base symbols are the 256 byte values instead of characters, any string in any language can be encoded, so no "unknown" token is needed. GPT-2 and later models use this variant.
