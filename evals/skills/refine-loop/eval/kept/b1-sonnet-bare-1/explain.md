# The Bias-Variance Tradeoff

For squared-error loss, a model's expected error on new data decomposes as:

    expected error = bias² + variance + irreducible noise

- **Bias** is error from wrong modeling assumptions. A straight line fit to curved data stays off however much data you give it. High bias means underfitting.
- **Variance** is how much the fitted model changes when trained on a different sample from the same source. A high-degree polynomial bends to fit every point, so each sample yields a very different curve. High variance means overfitting.
- **Irreducible noise** is randomness in the data itself. No model removes it.

## Why it is a tradeoff

A more flexible model (more parameters, deeper trees, weaker regularization) can match the true pattern more closely, so bias falls. But it also fits the quirks of its training sample, so variance rises. Simpler models do the reverse.

Training error keeps falling as flexibility grows, so it cannot show this. Held-out error is typically U-shaped: it drops while bias dominates, then climbs once variance does. The best model sits near the bottom.

## Controlling it

- Pick complexity with cross-validation.
- Regularize (ridge, lasso, dropout) to cut variance at a small cost in bias.
- Add data, which lowers variance but not bias.
- Average models (bagging, random forests) to lower variance.

The U-shape is not universal: very large neural networks can show "double descent," where test error falls again once the model fits the training data exactly.
