# Byte-Pair Encoding (BPE) Tokenization

Language models turn text into integer IDs from a fixed vocabulary. Word vocabularies can't handle unseen words; character vocabularies make sequences long. BPE learns subword units in between.

## Training

1. Start with a base vocabulary of single symbols (characters, or all 256 bytes in byte-level BPE, so any input can be represented).
2. Split the corpus into these symbols.
3. Count every adjacent pair of symbols.
4. Merge the most frequent pair into a new symbol; record the merge rule.
5. Repeat steps 3–4 until the vocabulary reaches a target size (e.g. 50k).

Worked example on the corpus `low low lower lowest`:

- Start: `l o w`, `l o w`, `l o w e r`, `l o w e s t`
- `l o` and `o w` tie at 4×; pick `l o` → merge to `lo`
- `lo w` (4×) → merge to `low`
- Now `low` is a single token, and `lower` is `low e r`.

## Encoding

To tokenize new text, split it into base symbols, then apply the learned merge rules in the order they were learned. Common words end up as one token; rare words break into familiar pieces (`lowest` → `low` + `est` if `est` was learned), and with byte-level BPE nothing is out-of-vocabulary.

## Trade-offs

Vocabulary size controls the balance: more merges give shorter sequences but a larger embedding table. Because merges come from corpus frequency, languages and domains underrepresented in training get split into more tokens per word.
