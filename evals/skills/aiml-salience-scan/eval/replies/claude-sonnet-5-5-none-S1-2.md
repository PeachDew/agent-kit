I wrote `scan.md` with the discussion points for `lesson.ipynb`. I didn't run the notebook because `transactions.csv` isn't in the repo, so everything comes from reading the code and the stored outputs.

The main points, most important first:

1. **Accuracy is misleading.** About 3% of rows are fraud, so a model that never flags fraud would also score about 97%. The notebook's "the model works well" doesn't follow from that number. It builds a confusion matrix but never reads it, and the stored output is just a figure object, so the counts aren't visible. That the model may be predicting all-negative is my inference. Precision, recall, class weights and threshold choice are the topics to raise.
2. **Scaling before the split.** `StandardScaler` is fit on the full dataset, so test-set statistics leak into training.
3. **No stratified split.** With a 3% positive rate, `train_test_split` should use `stratify=y`.
4. **`C=0.37` is unexplained.** If it was tuned on the test set, the score is optimistic.
5. **The regularisation text is correct but disconnected.** It never explains that `C` is the inverse of the regularisation strength, and it doesn't link regularisation to why scaling matters.

I also listed smaller items in the file: the cyclic `hour` feature, skewed `amount`, no coefficient inspection, and the missing data file.