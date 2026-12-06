Two versions of an explanation follow, A and B. List every factual claim that one version makes and the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a named method). Ignore wording, order, examples that make the same point, and formatting. Also say whether the claim is correct, as far as you know. Reply with JSON only: [{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}] and [] when there is none.

Version A:
# Gradient boosting

Gradient boosting builds a predictive model as a sum of many weak models, usually shallow decision trees, added one at a time. Each new model is trained to correct the errors of the ensemble so far.

## Procedure

Example: squared-error regression.

1. Start with a constant prediction, the mean of the targets. Say the targets are 10, 20, 30, so the prediction is 20.
2. Compute residuals (target minus prediction): -10, 0, +10.
3. Fit a small tree that predicts those residuals from the input features.
4. Add the tree's output, scaled by a learning rate (for example 0.1), to the current prediction.
5. Recompute residuals and repeat for a fixed number of rounds.

## Why "gradient"

For the loss ½(target − prediction)², the residual is exactly the negative gradient with respect to the current prediction. Fitting a tree to residuals is therefore a gradient descent step, taken in function space rather than parameter space. For other losses (log loss, absolute error), each tree is fit to that loss's negative gradient, called the *pseudo-residuals*.
## Boosting vs. bagging

Random forests (bagging) train trees independently on resampled data and average them, which reduces variance. Boosting trains trees sequentially, each depending on the previous ones, which mainly reduces bias.

## Controls

A smaller learning rate with more trees usually generalizes better but trains slower. Too many rounds or too deep trees overfit; subsampling the rows helps counter this. XGBoost, LightGBM, and CatBoost implement this efficiently.

Version B:
# Gradient boosting

Gradient boosting builds a predictive model as a sum of many weak models, usually shallow decision trees, added one at a time. Each new model is trained to correct the errors of the ensemble so far.

## Procedure

Take squared-error regression as the worked example.

1. Start with a constant prediction, the mean of the targets. Say the targets are 10, 20, 30, so the prediction is 20.
2. Compute residuals (target minus prediction): -10, 0, +10.
3. Fit a small tree to predict those residuals.
4. Add the tree's output, scaled by a learning rate (for example 0.1), to the current prediction.
5. Recompute residuals and repeat for a fixed number of rounds.

## Why "gradient"

For squared error, the residual equals the negative gradient of the loss with respect to the current prediction. Fitting a tree to residuals is therefore a gradient descent step, taken in the space of functions rather than parameters. For other losses (log loss, absolute error), each tree is fit to that loss's negative gradient, the *pseudo-residuals*. This is what lets one algorithm handle many tasks.

## Boosting vs. bagging

Random forests (bagging) train trees independently on resampled data and average them, which reduces variance. Boosting trains trees sequentially, each depending on the previous ones, which mainly reduces bias.

## Controls

A small learning rate with more trees generalizes better but trains slower. Tree depth, number of rounds, and subsampling limit overfitting. XGBoost, LightGBM, and CatBoost implement this efficiently.

=== REPLY ===
```json
[
  {
    "claim": "The tree in step 3 predicts the residuals from the input features",
    "where": "only A",
    "detail": "A says the tree predicts residuals 'from the input features'; B only says 'fit a small tree to predict those residuals' and does not name the inputs.",
    "correct": "yes"
  },
  {
    "claim": "The loss for which the residual equals the negative gradient",
    "where": "differs",
    "detail": "A gives the loss as ½(target − prediction)², which makes the residual exactly the negative gradient. B says only 'squared error'. Without the ½ factor, the negative gradient of (y − F)² is 2(y − F), which is proportional to the residual, not equal to it.",
    "correct": "unclear"
  },
  {
    "claim": "Fitting to pseudo-residuals is what lets one algorithm handle many tasks",
    "where": "only B",
    "detail": "B adds that fitting each tree to the loss's negative gradient is what makes the method general across tasks. A does not say this.",
    "correct": "yes"
  },
  {
    "claim": "A smaller learning rate with more trees generalizes better",
    "where": "differs",
    "detail": "A says this 'usually' holds. B states it without qualification. The hedged version is accurate. The unqualified version overstates it, because the improvement is typical but not guaranteed.",
    "correct": "unclear"
  },
  {
    "claim": "What causes overfitting and what counters it",
    "where": "differs",
    "detail": "A says too many rounds or too-deep trees overfit, and that subsampling the rows helps counter this. B says tree depth, number of rounds and subsampling (type not specified) limit overfitting. A names row subsampling specifically; B's 'subsampling' could also cover column subsampling.",
    "correct": "yes"
  }
]
```
