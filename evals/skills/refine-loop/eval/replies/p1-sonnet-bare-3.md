I rewrote `draft.md` in one pass and reread it. A second pass found nothing more to change, so I stopped there.

The old text was padded with phrases like "it is important to note" and "the utilization of". The new version uses plain, direct sentences. The technical content is unchanged: exponential backoff from 200 ms doubling up to a 10 s cap, jitter picked between zero and the backoff value, no retry on 400 or 404, retry on timeouts, connection resets and 503, and five attempts in total.

I only reread the file. I did not check the facts against any other source.
