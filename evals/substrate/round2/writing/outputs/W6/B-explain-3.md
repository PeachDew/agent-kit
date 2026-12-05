`git stash pop` applies the most recent stash entry (`stash@{0}`) to your working tree and then removes that entry from the stash list. It is equivalent to `git stash apply` followed by `git stash drop`.

- **Conflicts:** if applying the stash conflicts with your current changes, the stash entry is not dropped. You resolve the conflicts, then run `git stash drop` yourself.
- **Specific entry:** `git stash pop stash@{2}` pops an entry other than the latest.
- **Staged state:** by default, changes that were staged when you stashed come back unstaged. `git stash pop --index` restores the staging as well.
- **Branch:** the stash applies to whatever branch you have checked out, not necessarily the one where you created it.

Use `git stash apply` instead if you want to keep the entry in the stash, for example to apply the same changes to several branches.