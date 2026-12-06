I wrote the discussion points to `scan.md`, ranked by importance. I didn't run the notebook, because `transactions.csv` isn't in the repo. The 3% fraud rate and the 0.97 accuracy come from the notebook's own text and output.

1. **The accuracy claim doesn't hold.** About 3% of rows are fraud, so predicting "not fraud" every time also scores about 97%. Cell 7's "the model works well" has no evidence behind it, and the notebook never shows precision or recall for the fraud class.
2. **The confusion matrix image is random colour noise.** The PNG saved in cell 8 isn't a real matrix, so no counts can be read from it. The notebook needs a re-run.
3. **Scaling happens before the train/test split (cell 3).** This leaks test-set statistics into training.
4. **The split isn't stratified.** With so few frauds, the test set could contain noticeably fewer than expected.
5. **Class imbalance is never handled.** There's no class weighting, and the decision threshold stays at the default 0.5.
6. **`C=0.37` is unexplained.** If it was tuned against the test set, that is a second leak. The regularisation text also never says that a smaller `C` means a stronger penalty.

Smaller items are also in the file: the cyclic `hour` feature, the missing CSV, and the regularisation text coming after the code it describes.