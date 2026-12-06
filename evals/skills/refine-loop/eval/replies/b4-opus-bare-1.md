I made four editing passes on `explain.md`, and a final read-through found nothing more to fix. It is now 248 words by `wc -w`, under the 250 limit.

The changes:
- **Corrected a mistake:** the Limitations section said a low IoU threshold makes overlapping objects "merge into one detection." That's wrong: NMS deletes the lower-scoring box. It now reads "NMS deletes real objects that overlap, such as people in a crowd."
- **Fixed a grammar problem:** the IoU sentence read as though the measure itself makes the decision. It now reads "NMS judges whether two boxes cover the same object by their IoU."
- **Made the steps unambiguous:** step 3 now says to *move* the top box to the output, so it's clear it leaves the candidate list and that the loop ends when "no candidates remain."
- **Tightened the example:** it now says IoU 0.8 is above the threshold, which is why B is deleted, and the passive, choppy wording is gone.
- **Smaller fixes:** the opening section now ends by saying what NMS does. I also cut repeated wording ("highest-scoring" right after the sort step, "Soft-NMS softens") and shortened lines to stay under the word limit.

"Reads clearly and naturally" is my own judgement from rereading the file. Nobody else has reviewed it.
