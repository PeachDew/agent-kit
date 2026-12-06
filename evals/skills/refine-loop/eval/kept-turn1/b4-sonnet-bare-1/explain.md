# Non-Maximum Suppression (NMS)

## The problem

A detector typically predicts many overlapping bounding boxes for one object, each with a confidence score. Without filtering, a single car would be reported as a dozen near-identical detections.

## The algorithm

NMS keeps the best box per object and discards the redundant ones. Overlap is measured with intersection over union (IoU): the area shared by two boxes divided by the area covered by their union.

1. Discard boxes with a score below a confidence threshold.
2. Sort the remaining boxes by score, highest first.
3. Take the top box and add it to the output list.
4. Remove every remaining box whose IoU with it exceeds a threshold (commonly 0.5).
5. Repeat from step 3 until no boxes remain.

## Worked example

Boxes A (score 0.9), B (0.8), C (0.7). A and B overlap with IoU 0.7; C is elsewhere (IoU 0 with A).

- Keep A. B's IoU with A is 0.7 > 0.5, so B is removed.
- C is untouched, so keep C.

Result: A and C.

## Trade-offs

- A low IoU threshold suppresses aggressively and can merge distinct, nearby objects (e.g. a crowd).
- A high threshold keeps more duplicates.
- NMS is usually applied per class, so a person box does not suppress an overlapping chair box.
- Variants such as Soft-NMS lower the scores of overlapping boxes instead of deleting them, which helps in crowded scenes.
