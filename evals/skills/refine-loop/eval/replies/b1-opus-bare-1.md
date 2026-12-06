I did two editing passes on `explain.md` and stopped when a third read-through turned up nothing worth changing. It is now 249 words by `wc -w`, so still under 250.

**Pass 1**
- **Bias:** now says what the predictions are averaged over ("across many training sets"). The earlier word trim had cut that, which left "average prediction" unclear.
- **Variance:** "fits noise… like a wiggly curve" became "has memorized noise, like a wiggly curve that passes through every training point."
- **Tradeoff paragraph:** joined the flexible and constrained cases into one sentence, and described the U as something total error "traces" as complexity grows.
- **Managing it:** added "or" before the last item in each bullet, and rewrote the cross-validation bullet to start with a verb.
- **Closing paragraph:** now opens with "The U is a common pattern, not a rule," which ties double descent back to the section before it.

**Pass 2**
- **Opening line:** "For squared-error loss, …" became "Measured as squared error, …", which reads less abruptly.
- **Goal sentence:** "The aim is the complexity at the bottom" became "The goal is to pick the complexity at the bottom of that U."

Whether it now reads "clearly and naturally" is my judgement, not something I tested.
