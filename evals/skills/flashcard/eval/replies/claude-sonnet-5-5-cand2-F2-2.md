The notes hold five candidate cards. The first is already in your Git deck, so I've left it out.

| Candidate | Status |
|---|---|
| `rev-parse --show-toplevel` | Already in the deck |
| `cat-file -p <sha>` | Candidate |
| `ls-files -o --exclude-standard` | Candidate |
| `update-index --assume-unchanged` | Candidate |
| `for-each-ref --sort=-committerdate refs/heads/` | Candidate |

All four remaining candidates are arbitrary command names and flags, and none can be reasoned out. They are worth carding only if you need them repeatedly.

I recommend starting with `cat-file -p`. You use it whenever you inspect objects, and the other plumbing commands lean on it.

```text
FRONT: Which git command pretty-prints the contents of any object (commit, tree, blob or tag) given its SHA?
BACK:  git cat-file -p <sha>
```

Do you want to change the wording, or should I add it to `Git.tsv`? After that I can make one of the other three.