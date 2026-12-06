I rewrote `draft.md` in one pass and stopped there. I didn't do a second read-through. It's now about half its original length, and it keeps the same content: backoff values (200 ms start, doubling, 10 s cap), jitter between zero and the backoff value, which errors to retry, and the five-attempt limit.

The main changes:
- I cut filler like "It is important to note" and "should be borne in mind".
- I replaced nominalizations such as "the utilization of" and "the addition of" with direct verbs.
- I turned the passive, hedged advice ("is recommended", "is advisable") into imperatives.
- I dropped the "leveraged" jargon.

I also made two small shifts in meaning. "A limit of five attempts is a sensible default" became "Make five attempts in total by default", which reads as a firmer instruction. "Is generally considered to be transient" became "is generally transient".
