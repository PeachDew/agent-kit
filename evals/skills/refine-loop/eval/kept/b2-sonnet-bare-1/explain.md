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
