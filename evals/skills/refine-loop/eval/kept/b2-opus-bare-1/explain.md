# Gradient Boosting

Gradient boosting builds a strong model from many weak ones, usually shallow decision trees, added one at a time. Each new tree corrects its predecessors' errors.

## Worked example

To predict house prices, start with a constant guess: the average, say $300k. A house that sold for $350k has an error, or residual, of +$50k. Fit a small tree that predicts every house's residual from its features. Add the tree's output to the model, scaled by a learning rate such as 0.1. If the tree predicts +$50k for that house, its estimate rises to $305k. Recompute residuals and repeat for hundreds of rounds.

## Why "gradient"

With squared-error loss, the residual is proportional to the negative gradient of the loss with respect to the prediction: the direction that lowers the loss fastest. Gradient boosting fits each tree to this negative gradient for any differentiable loss, such as log loss for classification. It is gradient descent where each step adds a tree instead of adjusting parameters.

## Key settings

- **Learning rate**: smaller steps generalize better but need more trees.
- **Number of trees**: too many overfit, so pick the count with early stopping on held-out data.
- **Tree depth**: limits how many features one tree can combine.

## Boosting vs. bagging

Random forests use bagging: they train trees independently and average them, which mainly reduces variance. Boosting trains trees in sequence, each fixing what the last missed, which mainly reduces bias.

Popular libraries: XGBoost, LightGBM, CatBoost.
