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
