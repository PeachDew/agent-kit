I made two editing passes on `explain.md` and stopped when a third read-through turned up nothing worth changing. `wc -w` puts it at 247 words, which counts the table's pipes and dashes, so it's still under 250.

**First pass (clarity):**
- "its test score is better than deployment will deliver" became "its test score overstates real-world performance."
- "Each fold refits the model" now says the reader refits the model in each fold, since a fold can't do anything itself.
- "Each test set comes strictly after the data used to train for it" became "Every test period comes strictly after the data the model was trained on."
- The Horizon point now says to make each test period as long as the model's real forecast horizon.

**Second pass (length):** the clarity edits pushed it to 260 words, so I shortened four phrases to get back under 250. The biggest cut was the gap point, which now ends "so nothing leaks across" instead of "so information cannot leak across the boundary."

I judged when it "reads naturally" by my own reading; nobody else reviewed it.
