Yes. Git allows it, but a rebase rewrites commit hashes, so the remote branch and your local one diverge and a plain `git push` is rejected. You have to force-push:

```
git push --force-with-lease
```

Prefer `--force-with-lease` over `--force`: it refuses to overwrite the remote if someone else pushed commits you haven't fetched, where `--force` would silently discard them.

Whether you should depends on who else uses the branch:

- **Only you** (a typical feature branch, even with an open pull request): safe, and common practice for tidying history or updating onto the latest `main`.
- **Others have based work on it**: avoid it. Their local history will no longer match the remote, and they will have to recover with `git pull --rebase` or `git reset --hard origin/<branch>`, with a risk of lost or duplicated commits. Coordinate first, or use `git merge` instead, which preserves existing hashes.
- **Shared long-lived branches** (`main`, `develop`, release branches): don't. These are often protected against force-pushes anyway.

One side effect on review platforms: force-pushing to a branch with an open pull request can detach or outdate existing review comments, and reviewers lose the ability to see only what changed since their last review. Some teams ask for no rebasing once review has begun for that reason.

If a rebase goes wrong, the pre-rebase commits are still reachable through `git reflog` and can be restored with `git reset --hard <hash>`.