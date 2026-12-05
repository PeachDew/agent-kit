It depends on whether you want to keep the changes and whether the commit has been pushed.

**Not pushed yet:**

- Keep the changes staged, remove only the commit:
  ```
  git reset --soft HEAD~1
  ```
- Keep the changes in your working tree, unstaged:
  ```
  git reset HEAD~1
  ```
- Throw the changes away entirely:
  ```
  git reset --hard HEAD~1
  ```
  This deletes uncommitted work in tracked files too. The commit itself stays recoverable through `git reflog` for a while, but anything never committed is gone.

**Already pushed:**

```
git revert HEAD
```

This adds a new commit that reverses the last one, leaving history intact, so it is safe on branches other people have pulled. Resetting and force-pushing instead rewrites history for everyone else on the branch.

If you only want to fix the commit message or add a forgotten file, `git commit --amend` does that without undoing anything (again, only before pushing).

The current directory is not a git repository, so I have not run any of these here.