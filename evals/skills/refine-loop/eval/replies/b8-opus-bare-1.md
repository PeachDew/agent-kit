I went over `explain.md` three times and stopped when a full read turned up nothing else to fix. It ends at 247 words by `wc -w`, so it's still under 250.

What changed:
- **Accuracy:** "To produce token *t*, … tokens 1…*t*" now reads "To produce the next token, … the latest token's query … every token so far." The old wording mixed up the token being predicted with the token whose query is used.
- **Flow:** the terse semicolon sentence about cost per step became two plain sentences. "Prefill" and "Decode" now both read as "the model does X."
- **Missing reason:** the bandwidth point now says why it happens: "reading it at every step makes memory bandwidth the bottleneck." The old line, "decoding is often limited by memory bandwidth," gave no reason.
- **Trims:** I cut words to make room for those changes, for example "however long the sequence," "as in," and "one parallel pass" became "parallel."

"Reads clearly and naturally" is my own judgment, not a measured test. The 250-word limit left almost no room, so I kept the cache-size formula and the list of fixes short rather than explaining them.
