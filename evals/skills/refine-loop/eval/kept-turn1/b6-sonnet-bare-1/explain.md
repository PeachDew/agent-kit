# Walk-forward validation

Random k-fold cross-validation shuffles observations, so a model can train on data from after the points it is tested on. For time series this is look-ahead leakage: autocorrelation and drift make the score optimistic, and it does not match deployment, where only the past is available.

Walk-forward validation (also called rolling-origin evaluation or time-series cross-validation) respects time order:

1. Pick an initial training window, e.g. observations 1–100.
2. Fit the model and forecast the next block (the horizon), e.g. 101–110.
3. Record the error on that block.
4. Move the origin forward, add the new data, refit, and forecast the next block, e.g. 111–120.
5. Repeat until the data runs out, then aggregate the errors (mean, plus the spread across folds).

Two window schemes exist:

- **Expanding window**: training always starts at observation 1 and grows. It uses all history and suits stable processes.
- **Sliding (rolling) window**: training keeps a fixed length and drops the oldest data. It suits processes that drift, since old data stops being relevant.

Practical points:

- Preprocessing (scaling, feature selection, imputation) must be fitted inside each training window only, or it leaks.
- If features use lagged values over a horizon, leave a gap between training and test so no training row overlaps the test period.
- Folds are correlated and each refit costs time, so use a coarser step if refitting is expensive.
- The result estimates performance under the same retraining schedule you would use in production.
