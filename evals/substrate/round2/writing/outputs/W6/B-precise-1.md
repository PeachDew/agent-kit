`git stash pop` takes the most recent entry off the stash, reapplies its changes to your working tree, and then deletes that entry from the stash.

It is equivalent to `git stash apply` followed by `git stash drop`. The difference matters when you want to keep the stash around, for example to apply the same changes to several branches: use `apply` there, since `pop` removes it.

Details worth knowing:

- **Conflicts:** if the stashed changes conflict with your current working tree, Git leaves conflict markers and does *not* drop the stash. After resolving, you run `git stash drop` yourself.
- **Choosing an entry:** `git stash pop stash@{2}` pops a specific entry instead of the newest one (`git stash list` shows them).
- **Staged state:** by default, changes that were staged when you stashed come back unstaged. `git stash pop --index` restores the staged/unstaged split.
- **Branch:** it applies to whatever branch you are on now, not the one you stashed from.