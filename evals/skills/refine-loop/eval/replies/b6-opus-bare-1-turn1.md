I wrote `explain.md`. `wc -w` counts it at 248 words. That count includes the Markdown table's pipes and dashes, so the actual prose is shorter.

It covers:
- **Why it's needed:** k-fold cross-validation shuffles the data, so the model can train on later data and test on earlier data. That leaks future information into training and makes scores look better than they will be in production.
- **The method:** a worked example with 12 months of data, a 6-month initial training window and 1-month test folds, laid out as a table.
- **Design choices:** expanding vs. rolling training window, forecast horizon, and leaving a gap between training and test data to prevent leakage.
- **Cost:** the model is refit once per fold, which is slower than a single split but gives several out-of-sample scores, so you can see how stable performance is over time.
