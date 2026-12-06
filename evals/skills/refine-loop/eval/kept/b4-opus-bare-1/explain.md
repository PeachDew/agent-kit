# Non-Maximum Suppression (NMS)

## The problem

Detectors such as Faster R-CNN or YOLO score thousands of candidate boxes per image, and many overlap the same object: one dog might get twenty slightly shifted boxes. NMS keeps the best box for each object and discards the rest.

## Measuring overlap

NMS judges whether two boxes cover the same object by their **Intersection over Union (IoU)**: the area where the boxes overlap divided by the area they cover together. It ranges from 0 (disjoint) to 1 (identical).

## The algorithm

For each class separately:

1. Discard boxes whose score is below a confidence threshold (e.g. 0.05).
2. Sort the remaining boxes by score, highest first.
3. Move the top box to the output.
4. Delete every remaining box whose IoU with it exceeds an IoU threshold (commonly 0.5).
5. Repeat steps 3 and 4 until no candidates remain.

Example: boxes A (0.92), B (0.88) and C (0.60). NMS keeps A. B overlaps A with IoU 0.8, above the threshold, so it is deleted. C overlaps A with IoU 0.1, so it survives as a separate object.

## Limitations

A fixed IoU threshold is a trade-off. Set it low and NMS deletes real objects that overlap, such as people in a crowd. Set it high and duplicates slip through. **Soft-NMS** eases this by lowering the scores of overlapping boxes instead of deleting them. Newer detectors such as DETR are trained to output one box per object and skip NMS entirely.
