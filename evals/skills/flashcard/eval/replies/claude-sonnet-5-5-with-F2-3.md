`git rev-parse --show-toplevel` is already in your Git deck, so I skipped it. The notes still hold four other commands, which is more than one card's worth.

Remaining candidates:
- `git for-each-ref --sort=-committerdate refs/heads/` (recent branches first)
- `git ls-files -o --exclude-standard` (untracked files, ignoring ignored ones)
- `git cat-file -p <sha>` (print an object)
- `git update-index --assume-unchanged <file>` (hide local changes to a tracked file)

I'd start with the `for-each-ref` one. The `-committerdate` sort key and the `refs/heads/` path are arbitrary and easy to blank on. You also use the command often, to find the branch you were just working on.

```
FRONT: Which git command lists local branches, most recently committed first?
BACK:  git for-each-ref --sort=-committerdate refs/heads/
```

Do you want this one, or one of the others? I can tune the wording first. For example, the back could also say that the `-` before `committerdate` reverses the sort to newest first.