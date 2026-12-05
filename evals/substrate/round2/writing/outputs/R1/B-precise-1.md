Yes. The catch is that rebasing rewrites commits, so your local branch and the pushed one diverge, and a plain `git push` will be rejected. You have to force-push:

```
git push --force-with-lease
```

`--force-with-lease` refuses to overwrite the remote if someone else pushed commits you haven't fetched, where plain `--force` would silently delete them.

Whether it's a good idea depends on who else uses the branch:

- **Only you** (a typical feature branch or PR branch): fine, and common practice.
- **Others have pulled it or based work on it**: avoid it, or coordinate first. Their history will no longer match the remote, and they'll have to recover with `git pull --rebase` or a reset, with a risk of duplicated or lost commits.
- **Shared branches like `main`**: don't. These are often protected against force-pushes anyway.

If the branch has an open pull request, the force-push updates it in place, though review comments tied to old commits may become detached on some platforms.