It depends on whether you want to keep the changes and whether the commit has been pushed.

**Not pushed yet**

- Undo the commit, keep the changes staged:
  ```
  git reset --soft HEAD~1
  ```
- Undo the commit, keep the changes in your working files but unstaged:
  ```
  git reset HEAD~1
  ```
- Undo the commit and throw the changes away:
  ```
  git reset --hard HEAD~1
  ```
  This also deletes any other uncommitted changes to tracked files, so run `git status` first.

**Already pushed**

Create a new commit that reverses it, which leaves shared history intact:
```
git revert HEAD
```
Resetting and force-pushing instead rewrites history that others may have pulled, so use that only on a branch that is yours alone.

**If you only want to fix the commit** (wrong message, forgotten file), amend it instead of undoing it:
```
git add <file>
git commit --amend
```

If you reset by mistake, `git reflog` lists the commit's hash and `git reset --hard <hash>` brings it back.