`git stash pop` takes the most recent stash entry, reapplies its changes to your working directory, and then deletes that entry from the stash list.

A typical use:

```
git stash          # shelve uncommitted changes; working tree is now clean
git pull           # do something that needed a clean tree
git stash pop      # bring the changes back and drop the stash entry
```

Details that matter in practice:

- **It differs from `git stash apply` in one way:** `apply` reapplies the changes but keeps the entry in the stash list, while `pop` removes it. Use `apply` if you want to put the same changes on several branches.
- **On conflict, the stash is not dropped.** If the stashed changes conflict with what is now in your working tree, Git leaves conflict markers in the files and keeps the stash entry. After resolving, remove it yourself with `git stash drop`.
- **You can pop an older entry** by naming it: `git stash pop stash@{2}`. `git stash list` shows what is there.
- **Staged state is not restored by default.** Changes you had staged come back as unstaged unless you run `git stash pop --index`.
- **It applies to whatever branch you are on,** not necessarily the one where you stashed.