I wrote a 245-word explanation of gradient boosting to `explain.md` (counted with `wc -w`; the first draft was 265 words, so I cut it down).

It covers:
- **The core idea:** shallow trees are added one at a time, and each new tree corrects the errors of the ones before it.
- **Worked example:** predicting house prices by repeatedly fitting trees to the residuals (the leftover errors), each scaled by a learning rate.
- **Why it's called "gradient":** with squared-error loss, the residual is proportional to the negative gradient of the loss. Fitting each tree to the negative gradient works for any differentiable loss, which amounts to gradient descent over functions instead of parameters.
- **Main settings:** learning rate, number of trees (with early stopping), and tree depth.
- **Boosting vs. bagging:** boosting mainly reduces bias; bagging, as in random forests, mainly reduces variance.

While trimming, I corrected two technical errors in my first draft:
- **"Equals" vs. "proportional to":** with plain squared error, (y−f)², the residual is proportional to the negative gradient, not equal to it. It's only equal if the loss is defined as ½(y−f)².
- **Absolute error as an example:** I had given it as an example of a differentiable loss, but it isn't differentiable at zero, so I removed it.
