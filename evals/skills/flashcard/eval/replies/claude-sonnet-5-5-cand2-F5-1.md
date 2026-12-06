I reworded the front in `Flashcards/Git.tsv` and checked the file afterwards. The line is now:

`Which git command prints the top-level directory of the working tree?` ⇥ `git rev-parse --show-toplevel`

The back is unchanged, and the header and the other two cards are untouched.

My first edit dropped the tab between front and back. I restored it and confirmed it with `cat -et`.

**Anki side effect:** Anki matches imported lines by their front. When you import the file, the reworded line will be added as a new card. The old card, "Which git command prints the repository root directory?", stays in Anki with its review history until you delete it there. Import `Git.tsv` in Anki to pick up the change.