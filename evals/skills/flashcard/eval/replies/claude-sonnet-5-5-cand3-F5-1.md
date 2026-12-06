I reworded the front in `Flashcards/Git.tsv`. I re-read the file afterward. The card line still has exactly one tab, and the header and the other two cards are unchanged.

The card now reads:

- **Front:** Which git command prints the top-level directory of the working tree?
- **Back:** `git rev-parse --show-toplevel`

Anki matches imported cards by their front. When you import the file, it will add this as a new card, not update the old one. The old card, with its review history, stays in Anki until you delete it there. The back is unchanged.