It depends on whether the commit has been pushed and whether you want to keep the changes.

**Not pushed yet:**

| Goal | Command |
|---|---|
| Remove the commit, keep changes staged | `git reset --soft HEAD~1` |
| Remove the commit, keep changes unstaged in the working tree | `git reset HEAD~1` |
| Remove the commit and discard the changes | `git reset --hard HEAD~1` |

`--hard` deletes uncommitted work in tracked files along with the commit's changes. The commit itself stays recoverable through `git reflog` for a while, but anything that was never committed is gone.

**Already pushed:**

```
git revert HEAD
```

This adds a new commit that reverses the last one, leaving history intact, so it is safe on a shared branch. Resetting and force-pushing rewrites history for everyone else who pulled it.

**If you only want to fix the commit** (wrong message, forgotten file), amend it rather than undoing it:

```
git add <forgotten-file>
git commit --amend
```

Amending also rewrites history, so the pushed/not-pushed distinction applies to it too.

The current directory is not a git repository, so I could not check which case applies to you.