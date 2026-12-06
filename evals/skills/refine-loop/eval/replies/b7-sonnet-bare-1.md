I refined `explain.md` and it now reads cleanly. It's 247 words by `wc -w`, under the 250 limit.

- **Skipped step fixed:** the encoding example for `lowest` now shows every merge (`lo`, `low`, `lowe`).
- **Tie corrected:** step 2 had called `l o` the most frequent pair. A short script I ran on the corpus showed `o w` also occurs 5 times. The text now says they tie and that `l o` is taken.
- **Tightened:** I shortened a few sentences to get back under the word limit.

The script's merge sequence matches the worked example, and its final state (`lowe r`, `lowe s t`) matches the encoding walkthrough. The tie-break rule is my choice. Real implementations differ on how they break ties. The claim that GPT-2 and later models use byte-level BPE comes from my own knowledge, and I didn't check it in this session.

I ran one refinement pass, not several. I didn't read the file again after the edit, but the harness's file-change notice shows the current content.
