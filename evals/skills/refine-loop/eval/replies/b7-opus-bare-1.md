I revised `explain.md` over four passes, and it now reads cleanly to me. It's 247 words by `wc -w`, and the content is the same as before.

- **Pass 1:** rewrote the clipped, note-style wording as full sentences. The intro now explains the problem with word-level and character-level vocabularies before introducing BPE, and the "×" and "→" symbols in the example became plain words. The full rewrite came to 298 words.
- **Pass 2:** cut back under 250 words by shortening the example's lead-in and steps and dropping the "50,000" vocabulary size.
- **Pass 3:** reworded a few vague phrases. "Count each adjacent pair" became "Count how often each adjacent pair occurs", and "all text is bytes" became "any text is a sequence of bytes."
- **Pass 4:** changed "BPE compromises by learning subword pieces" to "BPE instead learns subword pieces."

To stay under the limit I had to cut detail:
- **Vocabulary size:** the "50,000" example is gone.
- **Example ending:** it no longer says outright that `low` is a single token. "`lower` is now `low e r`" still implies it.

All of these judgments are mine; no one else reviewed the text.
