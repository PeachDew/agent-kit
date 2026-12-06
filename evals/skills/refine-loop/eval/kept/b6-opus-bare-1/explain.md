# Walk-forward validation for time-series models

Standard k-fold cross-validation splits data into random folds, so a model might train on March and test on February. With time series, that is leakage: the model has seen the future, so its test score overstates real-world performance.

Walk-forward validation preserves time order. Every test period comes strictly after the data the model was trained on.

## Worked example

Take 12 months of daily sales, a 6-month initial training window, and a 1-month test horizon:

| Fold | Train   | Test |
|------|---------|------|
| 1    | Jan–Jun | Jul  |
| 2    | Jan–Jul | Aug  |
| 3    | Jan–Aug | Sep  |
| …    | …       | …    |
| 6    | Jan–Nov | Dec  |

In each fold, refit the model, forecast the test month, and record the error. The final score averages the six folds' errors.

## Choices to make

- **Expanding or rolling window.** The table uses an expanding window: training always starts in January. A rolling window has a fixed length (say, the most recent 6 months), which suits data whose patterns drift.
- **Horizon.** Make each test period as long as the model's real forecast horizon.
- **Gap.** If features use lagged values or labels arrive late, leave a gap between training and test periods so nothing leaks across.

## Cost

Refitting once per fold is slower than a single train/test split. In return, you get several out-of-sample scores, which show how stable performance is over time.
