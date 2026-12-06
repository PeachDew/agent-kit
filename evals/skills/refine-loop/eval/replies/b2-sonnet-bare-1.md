I revised `explain.md` in one pass. It now reads cleanly and is 245 words by `wc -w`, under the 250 limit. I didn't run further passes because I found nothing else to fix on a re-read.

Changes:
- **Factual fix:** the Controls section said that tree depth and number of rounds "limit overfitting". More rounds and deeper trees increase it. The section now says too many rounds or too-deep trees overfit, and that subsampling rows helps counter this.
- **Precision:** the claim that the residual equals the negative gradient holds only for the loss ½(target − prediction)². The text now says so. For plain squared error the gradient is twice the residual.
- **Clarity:** step 3 now says the tree predicts residuals from the input features. The learning-rate sentence now says "usually generalizes better", since that is a tendency rather than a guarantee.
- **Trimmed to stay under the limit:** I shortened the "Example" lead-in and cut the closing sentence of the "Why gradient" section.

I haven't committed anything.
