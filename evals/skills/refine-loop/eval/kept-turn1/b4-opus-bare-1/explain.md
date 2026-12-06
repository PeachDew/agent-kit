# Non-Maximum Suppression (NMS)

## The problem

Detectors such as Faster R-CNN or YOLO score thousands of candidate boxes per image, and many overlap the same object: one dog might get twenty slightly shifted boxes. We want one box per object.

## Measuring overlap

To decide whether two boxes cover the same object, the usual measure is **Intersection over Union (IoU)**: the area where the boxes overlap divided by the area they cover together. It ranges from 0 (disjoint) to 1 (identical).

## The algorithm

Run this separately for each class:

1. Discard boxes whose score is below a confidence threshold (e.g. 0.05).
2. Sort the remaining boxes by score, highest first.
3. Take the top box and add it to the output.
4. Remove every remaining box whose IoU with that box exceeds an IoU threshold (commonly 0.5).
5. Repeat from step 3 until no boxes remain.

Example: boxes A (0.92), B (0.88), C (0.60). A is kept. B overlaps A with IoU 0.8, so it is removed. C overlaps A with IoU 0.1, so it survives as a separate object.

## Limitations

A fixed IoU threshold is a trade-off. Set it low and two genuinely overlapping objects (people in a crowd) merge into one detection. Set it high and duplicates slip through. **Soft-NMS** addresses this by lowering the scores of overlapping boxes instead of deleting them. Some newer detectors, such as DETR, are trained to output one box per object and skip NMS entirely.
