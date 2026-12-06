I wrote the explanation to `explain.md`. It is 249 words by `wc -w`, which also counts the Markdown symbols, so the prose alone is a little shorter.

It covers:
- **Why BPE exists:** whole-word vocabularies can't handle new words, and single-character vocabularies make sequences long.
- **Training:** the five-step merge loop, with a worked example on the text `low low lower lowest`.
- **Encoding:** how new text is split using the learned merges in order.
- **Trade-offs:** larger vocabularies mean shorter sequences but a bigger model, and languages with little training data get split into more tokens.

Two details are hedged on purpose because the simpler version would be wrong:
- **Tie in the example:** the pairs `l o` and `o w` both appear 4 times, so the text says it picks `l o` instead of calling it the single most frequent pair.
- **Unknown input:** "nothing is out-of-vocabulary" is limited to byte-level BPE. Character-level BPE can still meet characters it never saw in training.
