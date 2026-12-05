It depends on whether you want to keep the changes and whether the commit has been pushed.

**Not pushed yet:**

- Keep the changes staged, remove only the commit:
  ```
  git reset --soft HEAD~1
  ```
- Keep the changes in your working files, unstaged:
  ```
  git reset HEAD~1
  ```
- Discard the commit and its changes entirely:
  ```
  git reset --hard HEAD~1
  ```
  This deletes the changes from your working files, along with any other uncommitted changes to tracked files. The commit itself stays recoverable through `git reflog` for a while, but uncommitted work does not.

**Already pushed:**

```
git revert HEAD
```

This adds a new commit that reverses the last one, leaving history intact, so nobody who has pulled is disrupted. Resetting and force-pushing also works, but it rewrites shared history, so use it only on a branch nobody else uses.

If you only want to fix the commit message or add a forgotten file, `git commit --amend` does that without undoing anything (again, only before pushing).