# The Bias-Variance Tradeoff

Measured as squared error, a model's expected error on new data splits into three parts:

**Expected error = Bias² + Variance + Irreducible noise**

- **Bias** is how far the model's predictions, averaged across many training sets, sit from the true values. High bias means the model is too simple for the real pattern, like a straight line fit to a curve. This is **underfitting**.
- **Variance** is how much the predictions shift when the model is trained on a different sample. High variance means the model has memorized noise, like a wiggly curve that passes through every training point. This is **overfitting**.
- **Irreducible noise** is randomness in the data itself. No model can remove it.

## The tradeoff

Making a model more flexible usually lowers bias but raises variance; constraining it does the reverse. As complexity grows, total error often traces a U: it falls while bias shrinks, then rises once variance takes over. The goal is to pick the complexity at the bottom of that U.

## Managing it

- **Reduce variance:** gather more data, add regularization (L1/L2, dropout), or average many models (bagging, random forests).
- **Reduce bias:** use a more expressive model, add features, or combine weak learners in sequence (boosting).
- **Find the balance:** compare candidate models on held-out data with cross-validation.

The U is a common pattern, not a rule. Very large neural networks can show "double descent," where test error falls again after passing the overfitting peak.
