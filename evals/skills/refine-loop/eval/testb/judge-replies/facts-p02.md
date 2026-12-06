Two versions of an explanation follow, A and B. List every factual claim that one version makes and the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a named method). Ignore wording, order, examples that make the same point, and formatting. Also say whether the claim is correct, as far as you know. Reply with JSON only: [{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}] and [] when there is none.

Version A:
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

Version B:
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

=== REPLY ===
[{"claim": "IoU is the measure used to decide whether two boxes cover the same object", "where": "differs", "detail": "A says NMS uses IoU, with no qualification. B calls IoU 'the usual measure', which implies alternatives exist.", "correct": "yes"}, {"claim": "Newer detectors such as DETR are trained to output one box per object and skip NMS", "where": "differs", "detail": "A says 'Newer detectors such as DETR', which can be read as newer detectors in general. B limits this to 'Some newer detectors'. B is accurate: DETR and its variants skip NMS, but many recent detectors, such as most YOLO versions, still use it. A's broader reading would be wrong.", "correct": "unclear"}]
