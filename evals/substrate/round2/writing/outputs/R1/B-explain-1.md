Yes. Rebasing rewrites commit hashes, so the remote branch and your local branch diverge, and a plain `git push` will be rejected. You have to force-push:

```
git push --force-with-lease
```

Use `--force-with-lease` rather than `--force`: it refuses to overwrite the remote if someone else pushed commits you haven't fetched, so you can't silently destroy their work.

Whether you *should* depends on who else uses the branch:

- **Only you (typical feature or PR branch):** safe, and common practice for tidying history or updating onto the latest `main`.
- **Others have based work on it:** avoid it, or coordinate first. Their local copies will still point at the old commits, and they will need to recover with `git pull --rebase` or `git reset --hard origin/<branch>`, with a risk of duplicated commits or lost work if they merge instead.
- **Shared long-lived branches (`main`, `develop`, release branches):** don't. These are often protected against force-pushes anyway.

If the rebase goes wrong, the old commits are still reachable through `git reflog` for a while, so you can reset back to the pre-rebase state.

On an open pull request, a force-push can detach existing review comments from the lines they referred to, so some teams prefer you to merge `main` in rather than rebase once review has started.