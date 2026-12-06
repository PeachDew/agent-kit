This covers more than one card's worth. There are five commands, and one is already in your deck.

| Command | Status |
|---|---|
| `git rev-parse --show-toplevel` | Already in your deck, so skip it. |
| `git cat-file -p <sha>` | Candidate. |
| `git ls-files -o --exclude-standard` | Candidate. The flags are arbitrary and hard to guess. |
| `git for-each-ref --sort=-committerdate refs/heads/` | Candidate. The flags are arbitrary and hard to guess. |
| `git update-index --assume-unchanged <file>` | Lowest priority. You'll rarely use it, and it's a known footgun. |

I recommend starting with `ls-files`. It passes all three gates: the `-o --exclude-standard` combination can't be reasoned out, a lookup interrupts your flow, and you'll need it again. Here is a draft:

```
FRONT: Which git command lists untracked files, excluding those matched by ignore rules?
BACK:  git ls-files -o --exclude-standard
```

Do you want this card, or one of the others first?