Yes. Rebasing rewrites the branch's commits, so your local branch and the remote copy diverge, and a plain `git push` will be rejected. You then have to overwrite the remote:

```
git push --force-with-lease
```

`--force-with-lease` refuses to push if the remote has commits you haven't fetched, so you don't silently wipe out someone else's work. Plain `--force` overwrites regardless.

Whether you should depends on who else uses the branch:

- **Only you** (a typical feature branch, even with an open PR): fine, and common practice for cleaning up history or updating onto the latest main.
- **Others have pulled it or based work on it**: avoid it. Their copies still hold the old commits, and their next pull will produce duplicate commits or conflicts. If you must, coordinate first; they will need to `git fetch` and `git reset --hard origin/<branch>` (after saving any local work) or rebase their own commits onto the new history.
- **Shared long-lived branches** (main, develop, release): don't. Use `git merge` or `git revert` instead. Many repos block force pushes there anyway.

One side effect on PRs: review comments attached to specific commits can become detached after a force push, so some teams prefer you stop rebasing once review has started.