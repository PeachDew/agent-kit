I made two refinement passes on `explain.md`. It's now 248 words by `wc -w`, under the 250 limit.

Changes:
- **Squared error:** the decomposition only holds for squared-error loss, so the intro now says that. The earlier version implied it held for any loss.
- **Bias example:** reworded to say the straight-line error "stays off however much data you give it". This makes the point that more data doesn't fix bias.
- **Training error:** "it cannot show this" replaces "it hides this".
- **Double descent:** moved to the end as a limit on the U-shape, instead of an opening "Caveat:". It now says it happens once the model fits the training data exactly.
- **Wording:** "Simpler models do the reverse" and "wrong modeling assumptions" are shorter. I needed the cuts to stay under the limit.

I stopped after two passes because the last read-through turned up nothing else worth changing. That is my judgment of the text. I haven't had anyone else read it. I haven't committed the file.
