Two versions of an explanation follow, A and B. List every factual claim that one version makes and the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a named method). Ignore wording, order, examples that make the same point, and formatting. Also say whether the claim is correct, as far as you know. Reply with JSON only: [{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}] and [] when there is none.

Version A:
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

Version B:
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

=== REPLY ===
```json
[
  {
    "claim": "Walk-forward validation is also called time-series cross-validation",
    "where": "only B",
    "detail": "Both give 'rolling-origin evaluation' as an alternative name. Only B adds 'time-series cross-validation'.",
    "correct": "yes"
  },
  {
    "claim": "The sliding window is also called a rolling window",
    "where": "only B",
    "detail": "B labels the scheme 'Sliding (rolling) window'. A says only 'Sliding'.",
    "correct": "yes"
  },
  {
    "claim": "The forecast block is called the horizon",
    "where": "only B",
    "detail": "B names the block forecast after each origin 'the horizon'. A does not name it.",
    "correct": "yes"
  },
  {
    "claim": "Random k-fold leakage is specifically a time-series problem",
    "where": "only B",
    "detail": "B limits the look-ahead leakage problem with 'For time series'. A states it without that condition.",
    "correct": "yes"
  },
  {
    "claim": "Cause of the need for a gap between training and test",
    "where": "differs",
    "detail": "A says the gap is needed when the target looks several steps ahead (e.g. a 5-day return), because the last training labels overlap the test period, and the gap should match that length. B says it is needed when features use lagged values over a horizon, so that no training row overlaps the test period, and gives no gap length. A's cause (label horizon overlap) is the standard reason. Lagged features look backward and do not by themselves make training labels overlap the test period, so B's stated cause is wrong.",
    "correct": "no"
  },
  {
    "claim": "Folds in walk-forward validation are correlated",
    "where": "only B",
    "detail": "B says the folds are correlated, which happens because training windows overlap. A mentions only the refit cost.",
    "correct": "yes"
  },
  {
    "claim": "What retraining schedule the score reflects",
    "where": "differs",
    "detail": "A says the score reflects the retraining schedule you simulated, so you must make it match production. B says the result reflects the same schedule you would use in production, as if that match were automatic. A's version is accurate. B's statement holds only if the simulation was set up to match production.",
    "correct": "unclear"
  }
]
```
