I wrote the explanation to `explain.md`. `wc -w` counts 246 words, Markdown headings included.

It has four short sections:
- **The problem:** a detector puts many overlapping boxes on the same object.
- **Measuring overlap:** Intersection over Union (IoU), defined before the algorithm needs it.
- **The algorithm:** the greedy steps (drop low scores, sort, keep the top box, remove boxes that overlap it too much, repeat), followed by a three-box worked example.
- **Limitations:** the trade-off in choosing the IoU threshold, plus two alternatives: Soft-NMS lowers the scores of overlapping boxes instead of deleting them, and DETR is trained so it doesn't need NMS at all.
