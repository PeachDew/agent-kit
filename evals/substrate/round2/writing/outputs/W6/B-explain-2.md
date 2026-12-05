`git stash pop` applies the most recent stash entry (`stash@{0}`) to your working tree and then deletes that entry from the stash list. It is equivalent to `git stash apply` followed by `git stash drop`.

Details that matter in practice:

- **Conflicts:** if applying the stash conflicts with your current files, git leaves conflict markers and does *not* drop the stash. After resolving, remove it yourself with `git stash drop`.
- **Specific entry:** `git stash pop stash@{2}` pops an entry other than the latest.
- **Staged state:** by default, changes that were staged when you stashed come back unstaged. `git stash pop --index` restores the staged/unstaged split.
- **Branch:** the stash applies to whatever branch you are on now, not necessarily the one where you created it.

Use `git stash apply` instead if you want to keep the entry in the stash list, for example to apply it to several branches.