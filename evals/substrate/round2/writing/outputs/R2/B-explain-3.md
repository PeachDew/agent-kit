It depends on whether you want to keep the changes and whether the commit has been pushed.

**Not pushed yet**

- Keep the changes staged, remove only the commit:
  ```
  git reset --soft HEAD~1
  ```
- Keep the changes in your working tree, unstaged:
  ```
  git reset HEAD~1
  ```
- Discard the commit and its changes entirely:
  ```
  git reset --hard HEAD~1
  ```
  This deletes the uncommitted work in tracked files too. The commit itself stays recoverable through `git reflog` for a while, but uncommitted changes that `--hard` overwrites are gone.

If you only want to fix the commit message or add a forgotten file, amend instead: `git commit --amend`.

**Already pushed**

Create a new commit that reverses it, which leaves the shared history intact:
```
git revert HEAD
```
Resetting and force-pushing (`git push --force-with-lease`) also works, but it rewrites history that others may have pulled, so use it only on a branch nobody else is using.

The current directory is not a git repository, so run these in the repo where the commit lives.