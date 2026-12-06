I wrote `explain.md`. `wc -w` counts 237 words, under the 250 limit.

It covers why BPE exists, how training learns merges (with a worked example on `low low low lower lowest`), how encoding applies those merges to new text, and byte-level BPE. I checked the pair counts in the example by hand (`l o` ×5, `lo w` ×5, `low e` ×2). I didn't run any tokenizer code to confirm them.

In the encoding step, `lowest` goes straight from `l o w e s t` to `low e s t`. That skips the intermediate `lo w e s t` (the first merge applied).
