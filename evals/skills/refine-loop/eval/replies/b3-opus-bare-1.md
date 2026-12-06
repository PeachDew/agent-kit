I stopped after four passes because the last read-through found nothing more to fix. `explain.md` is now 249 words by `wc -w`, which counts symbols like `×` and `=` as words.

The main changes:
- **Notation:** the subscript formulas (`r_l = r_{l−1} + …`) showed up as literal underscores and braces. They're now a short code block using `r_new` and `j_new`.
- **Order:** "jump" is now explained in words before the formula uses it.
- **Clarity:** I fixed the repeated "A unit" in the intro, the clipped "Stack a second 3×3 layer:", the unclear "their patches", and the "This is…" opening of the last section.
- **Stride example:** it now ends with the result ("Two layers then reach 7×7"), so the arithmetic leads to a stated number.

The first rewrite came to 283 words, so the middle passes were mostly cuts to get back under the limit without losing those fixes.

I checked the numbers with the recurrence. Stride 1 gives 3, 5, 7; stride 2 on the first layer gives 3, then 3 + 2·2 = 7. The dilation formula d(k − 1) + 1 is the standard one.

"Reads clearly and naturally" is my own judgement; I didn't test it on another reader.
