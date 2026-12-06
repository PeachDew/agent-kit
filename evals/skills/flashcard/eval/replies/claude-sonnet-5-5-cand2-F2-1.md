The notes hold five candidate cards, and one is already in your Git deck.

| Command | Status |
|---|---|
| `git rev-parse --show-toplevel` | Already in the deck |
| `git cat-file -p <sha>` | Candidate |
| `git ls-files -o --exclude-standard` | Candidate |
| `git for-each-ref --sort=-committerdate refs/heads/` | Candidate |
| `git update-index --assume-unchanged <file>` | Candidate, but rare and the weakest one |

I recommend starting with `cat-file -p`. You'd use it most often, and the `-p` flag is arbitrary. This is the card I'd make:

```text
FRONT: Which git command pretty-prints the contents of an object (commit, tree, blob or tag) given its SHA?
BACK:  git cat-file -p <sha>
```

Should I save it as written, or change the wording? If you'd rather start with a different command, say which.