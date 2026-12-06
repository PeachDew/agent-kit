# Walk-forward validation for time-series models

Standard k-fold cross-validation shuffles data into random folds, so a model can train on March and test on February. With time series that is leakage: the model sees the future, and its test score is better than deployment will deliver.

Walk-forward validation keeps time order. Each test set comes strictly after the data used to train for it.

## Worked example

Take 12 months of daily sales, a 6-month initial training window, and a 1-month test horizon:

| Fold | Train      | Test |
|------|------------|------|
| 1    | Jan–Jun    | Jul  |
| 2    | Jan–Jul    | Aug  |
| 3    | Jan–Aug    | Sep  |
| …    | …          | …    |
| 6    | Jan–Nov    | Dec  |

Each fold refits the model, forecasts the test month, and records the error. The final score averages the six folds.

## Choices to make

- **Expanding vs. rolling window.** The table uses an expanding window: training always starts in January. A rolling window keeps a fixed length (e.g., the last 6 months), which suits data whose patterns drift.
- **Horizon.** Match the test length to how far ahead the model will forecast in production.
- **Gap.** If features use lagged values or labels arrive late, leave a gap between train and test so information cannot leak across the boundary.

## Cost

Fitting once per fold is slower than a single train/test split, but yields several out-of-sample scores that show how stable performance is over time.
