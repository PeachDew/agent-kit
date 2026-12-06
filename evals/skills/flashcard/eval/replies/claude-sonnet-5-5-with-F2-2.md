This covers more than one card's worth. The notes have five commands, and your Git deck already has `git rev-parse --show-toplevel`, so that one is out.

Remaining candidates, ranked by how likely you are to blank on them mid-task (my judgment):

1. `git ls-files -o --exclude-standard`: lists untracked files minus ignored ones. The flags are arbitrary and easy to forget.
2. `git for-each-ref --sort=-committerdate refs/heads/`: lists branches by most recent commit. It has the most arbitrary syntax (the `-` sort prefix, the `refs/heads/` path).
3. `git cat-file -p <sha>`: pretty-prints an object. It's short and you'll likely absorb it through use, so it may fail the "needs a card" gate.
4. `git update-index --assume-unchanged <file>`: stops reporting local changes to a tracked file. It's rarely needed, so it likely fails the "repeatedly" gate.

My recommendation is #1. Here is a draft:

```
FRONT: Which git command lists untracked files, excluding those matched by ignore rules?
BACK:  git ls-files -o --exclude-standard
```

Do you want #1, or a different one?