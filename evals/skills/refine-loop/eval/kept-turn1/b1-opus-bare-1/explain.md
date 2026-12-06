# The Bias-Variance Tradeoff

For squared-error loss, a model's expected error on new data splits into three parts:

**Expected error = Bias² + Variance + Irreducible noise**

- **Bias** is the gap between the model's average prediction and the true value. High bias means the model is too simple to capture the real pattern, such as fitting a straight line to a curve. This is **underfitting**.
- **Variance** is how much the model's predictions change when it is trained on a different sample of data. High variance means the model fits noise in its particular training set, like a wiggly curve through every point. This is **overfitting**.
- **Irreducible noise** comes from randomness in the data itself. No model can remove it.

## The tradeoff

Making a model more flexible usually lowers bias but raises variance. Making it more constrained does the reverse. Total error is often U-shaped as complexity grows: it falls while bias shrinks, then rises once variance dominates. The goal is the complexity at the bottom of that U.

## Managing it

- **Reduce variance:** gather more data, add regularization (L1/L2, dropout), average many models (bagging, random forests).
- **Reduce bias:** use a more expressive model, add features, combine weak learners sequentially (boosting).
- **Find the balance:** use cross-validation to compare models on held-out data.

Very large neural networks can show "double descent," where test error falls again past the point of overfitting, so the U-shape is a common pattern rather than a law.
