`git stash pop` takes the most recent entry off your stash, reapplies its changes to your working directory, and then deletes that entry from the stash.

A typical use:

```
git stash          # shelve uncommitted changes; working tree is now clean
git pull           # do something that needed a clean tree
git stash pop      # bring the changes back and drop them from the stash
```

It differs from `git stash apply` only in the last step: `apply` reapplies the changes and keeps the stash entry, while `pop` removes it.

If the reapplied changes conflict with your current files, git leaves conflict markers and keeps the stash entry. After resolving the conflicts, remove it yourself with `git stash drop`.

By default it pops the newest entry (`stash@{0}`). To pop a different one, name it: `git stash pop stash@{2}`. `git stash list` shows what is there.

Staged changes come back unstaged unless you pass `--index`, which restores the staged/unstaged split as it was.