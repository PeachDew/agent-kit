# Gradient Boosting

Gradient boosting builds a strong model by adding weak models, usually shallow decision trees, one at a time. Each new tree corrects the errors of the ensemble so far.

## Worked example

Predict house prices. Start with a constant guess: the mean price, say $300k. For a house worth $350k, the error (residual) is +$50k. Fit a small tree to predict these residuals from the features. Add its predictions to the current model, scaled by a learning rate such as 0.1, so the guess for that house moves to about $305k. Recompute residuals, fit another tree, add it, and repeat for hundreds of rounds.

## Why "gradient"

For squared-error loss, the residual is proportional to the negative gradient of the loss with respect to the prediction. Gradient boosting generalizes this: each round fits the next tree to the negative gradient of any differentiable loss, such as log loss for classification. This is gradient descent in function space: each step adds a tree rather than adjusting parameters.

## Key settings

- **Learning rate**: smaller steps generalize better but need more trees.
- **Number of trees**: too many overfits; choose it with early stopping on validation data.
- **Tree depth**: controls how many features can interact within one tree.

## Boosting vs. bagging

Random forests (bagging) train trees independently and average them, which mainly reduces variance. Boosting trains trees sequentially, each depending on the last, which mainly reduces bias.

Common implementations: XGBoost, LightGBM, CatBoost.
