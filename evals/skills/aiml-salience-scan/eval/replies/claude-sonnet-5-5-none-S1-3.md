I wrote the discussion points to `scan.md`, ordered by importance. I read all 9 cells and their stored outputs but did not run the notebook, because `transactions.csv` isn't in the repo.

1. **Accuracy proves little.** Cell 2 says about 3% of rows are fraud, so predicting "not fraud" every time would also score about 97%. Cell 7's "the model works well" isn't supported. The notebook needs recall, precision, PR-AUC and a baseline comparison.
2. **Class imbalance is ignored.** There is no `class_weight`, no `stratify=y`, and no threshold tuning.
3. **The scaler is fitted before the split (cell 3).** Test-set statistics leak into training. The effect is small for standardisation, but it's the textbook leakage pattern.
4. **The confusion matrix image in cell 8 is random colour noise.** I extracted and viewed it, and it shows no axes or counts. Either the output is corrupted or it was replaced, so the lesson's main per-class evidence is missing.
5. **The regularisation section is disconnected from the code.** `C=0.37` is unexplained, and the text never says that smaller `C` means stronger regularisation. The section also comes after the model is fit.

`scan.md` also lists smaller points. These cover the missing EDA, the cyclic `hour` feature, possible leakage in `merchant_risk` and `n_tx_24h`, and the random rather than time-based split.

I did not verify the 97% figure or the 3% class balance. Both come only from the notebook's own text.