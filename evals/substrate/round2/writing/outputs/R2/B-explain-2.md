It depends on whether the commit has been pushed and whether you want to keep the changes.

**Not pushed yet:**

```bash
git reset --soft HEAD~1   # undo the commit, keep changes staged
git reset HEAD~1          # undo the commit, keep changes unstaged (default: --mixed)
git reset --hard HEAD~1   # undo the commit and discard the changes
```

`--hard` deletes uncommitted work in tracked files along with the commit's changes. The commit itself stays recoverable through `git reflog` for a while, but anything that was never committed does not.

**Already pushed to a shared branch:**

```bash
git revert HEAD
```

This adds a new commit that reverses the last one, leaving history intact so nobody else's clone breaks. Resetting and force-pushing rewrites history that others may have pulled, so use that only on a branch you alone work on (and then with `git push --force-with-lease`).

**If you only want to fix the commit (message or contents), not remove it:**

```bash
git commit --amend
```

The same pushed/unpushed caveat applies, since amending rewrites the commit.

The current directory is not a git repository, so I did not run any of this here.