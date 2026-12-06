# Walk-forward validation

Random k-fold cross-validation shuffles observations, so a model can train on data from after the points it is tested on. This is look-ahead leakage. Autocorrelation and drift make the score optimistic, and deployment never offers that advantage, because only the past is available.

Walk-forward validation (also called rolling-origin evaluation) keeps time order:

1. Choose an initial training window, e.g. observations 1–100.
2. Fit the model and forecast the next block, e.g. 101–110.
3. Record the error on that block.
4. Move the origin forward, add the new observations, refit, and forecast 111–120.
5. Repeat until the data runs out, then aggregate the errors (mean and spread across folds).

The training window can be built in two ways:

- **Expanding**: training always starts at observation 1 and grows. It uses all history and suits stable processes.
- **Sliding**: training keeps a fixed length and drops the oldest data. It suits drifting processes, where old data stops being relevant.

Practical points:

- Fit preprocessing (scaling, imputation, feature selection) on each training window only, or it leaks.
- If the target looks several steps ahead (say, a 5-day return), the last training labels overlap the test period. Leave a gap of that length between the two.
- Each fold needs a refit, so use a larger step between origins when fitting is expensive.
- The score estimates performance under the retraining schedule you simulated, so match it to production.
