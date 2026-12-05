Yes. Rebasing rewrites the branch's commits, so the remote copy no longer matches and a plain `git push` is rejected. You have to force-push, and whether that's safe depends on who else uses the branch.

**Only you use the branch** (typical feature branch, even with an open PR): safe. Rebase, then:

```
git push --force-with-lease
```

`--force-with-lease` refuses to overwrite the remote if someone pushed commits you haven't fetched, which plain `--force` would silently destroy.

**Others have pulled it or based work on it:** avoid rebasing. Their local history will diverge from the rewritten one, and they'll have to recover with `git pull --rebase` or `git reset --hard origin/<branch>`, with a risk of lost or duplicated commits. If you must, coordinate with them first. Otherwise, use `git merge` instead, which preserves existing history.

**Shared long-lived branches** (`main`, `develop`, release branches): don't. Many hosts block force-pushes to these by default.

One side effect on PRs: a force-push can detach review comments from the lines they referred to, and reviewers lose the ability to see "changes since last review" cleanly. Some teams prefer you stop rebasing once review starts for that reason.