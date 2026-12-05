`git stash pop` applies the most recent stash entry (`stash@{0}`) to your working tree and then removes that entry from the stash list. It is equivalent to `git stash apply` followed by `git stash drop`.

Details that matter in practice:

- **Conflicts:** if applying the stash conflicts with your current changes, the conflicts are left in the working tree for you to resolve and the stash entry is *not* dropped. After resolving, run `git stash drop` yourself.
- **Specific entry:** `git stash pop stash@{2}` pops an entry other than the newest.
- **Staged state:** by default, changes that were staged when you stashed come back unstaged. Use `git stash pop --index` to restore the index as well.
- **Branch independence:** the stash applies to whatever branch you are on, not necessarily the one where you created it.
- **Recovery:** a popped stash is gone from `git stash list`, but the commit still exists until garbage collection. Pop prints its hash when it drops the entry, and `git stash apply <hash>` restores it.

Use `git stash apply` instead if you want to keep the entry, for example to apply the same changes on several branches.