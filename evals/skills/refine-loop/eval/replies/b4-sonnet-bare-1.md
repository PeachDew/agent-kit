I revised `explain.md` in two passes, and it now counts 248 words by `wc -w`, under the 250 limit. The count includes headings and list markers.

- **Fix:** the trade-offs section said a low IoU threshold "merges" nearby objects. NMS deletes boxes, so it now says "delete real detections".
- **Wording:** step 5 now says to repeat steps 3 and 4 on the remaining boxes. The worked example now says that C becomes the next top box and is kept.
- **Length:** the first pass pushed the file to 269 words. I cut it back with tighter phrasing, including shorter trade-off bullets.

I stopped after two passes because I found nothing else worth changing. I did not re-read the final text in full after the last edits.
