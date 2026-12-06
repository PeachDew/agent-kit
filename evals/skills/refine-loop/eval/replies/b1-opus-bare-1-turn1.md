I wrote the explanation to `explain.md`. `wc -w` counts it at 247 words, including headings and markdown symbols.

It covers:
- **The error decomposition:** expected error = bias² + variance + irreducible noise.
- **The three parts:** what bias, variance and noise each mean, with underfitting and overfitting as examples.
- **The tradeoff:** the U-shaped total error as a model gets more complex.
- **How to manage it:** regularization, bagging and boosting, and cross-validation.
- **A caveat:** very large neural networks can show "double descent," so the U-shape is a common pattern rather than a rule.
