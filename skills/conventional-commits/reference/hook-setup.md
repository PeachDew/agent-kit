# Enforcing Conventional Commits with a git hook

A `commit-msg` hook validates every commit message against Conventional Commits
and strips machine-added attribution trailers before the commit is recorded. It
runs on `git commit` regardless of who commits (a person or an agent), so it is
the hard-enforcement layer that a CLAUDE.md instruction cannot guarantee on its
own.

This setup keeps one canonical script and points every repo at it, so behavior
changes in one place. It deliberately does not set a global `core.hooksPath`,
which would override and silently disable other repos' own hooks.

## 1. The canonical hook script

Save as `~/.claude/git-hooks/commit-msg` and `chmod +x` it:

```bash
#!/usr/bin/env bash
# Conventional Commits gate, plus a stripper for Claude attribution trailers.
# Strip trailers first, then validate against Conventional Commits 1.0.0.
# Bypass once with:  git commit --no-verify
set -euo pipefail

MSG_FILE="$1"
LINT="$HOME/.claude/skills/conventional-commits/scripts/lint-commit.sh"

tmp="$(mktemp)"; tmp2="$(mktemp)"
trap 'rm -f "$tmp" "$tmp2"' EXIT

# 1. Remove Claude attribution lines anywhere in the message, then drop any
#    blank lines left dangling at the end. A human "Co-authored-by:" that does
#    not name Claude is preserved.
awk '
  { buf[++c] = $0 }
  END {
    for (i = 1; i <= c; i++) {
      low = tolower(buf[i])
      if (low ~ /^[[:space:]]*co-authored-by:.*claude/)        drop[i] = 1
      else if (low ~ /generated with[[:space:]].*claude code/) drop[i] = 1
    }
    last = 0
    for (i = 1; i <= c; i++) if (!drop[i] && buf[i] ~ /[^[:space:]]/) last = i
    for (i = 1; i <= last; i++) if (!drop[i]) print buf[i]
  }
' "$MSG_FILE" > "$tmp"
cp "$tmp" "$MSG_FILE"

# 2. Skip messages git generates that are not meant to be conventional.
header="$(grep -vE '^[[:space:]]*#' "$MSG_FILE" | grep -vE '^[[:space:]]*$' | head -n1 || true)"
case "$header" in
  "Merge "*|"Revert "*|"Reapply "*|"fixup! "*|"squash! "*|"amend! "*) exit 0 ;;
esac

# 3. Lint a comment-stripped copy (git removes '#' lines after this hook runs).
grep -vE '^[[:space:]]*#' "$MSG_FILE" > "$tmp2" || true
if ! "$LINT" -f "$tmp2"; then
  echo "" >&2
  echo "commit-msg: message is not Conventional Commits (errors above)." >&2
  echo "Fix it, or bypass once with:  git commit --no-verify" >&2
  exit 1
fi
exit 0
```

It depends on this skill's `scripts/lint-commit.sh` being at the path above. If
the skill lives elsewhere, edit the `LINT=` line.

## 2. Turn it on for a single existing repo

Symlink the repo's hook at the canonical script (so edits propagate):

```bash
ln -sf ~/.claude/git-hooks/commit-msg <repo>/.git/hooks/commit-msg
```

If the repo already has a `commit-msg` hook, do not overwrite it blindly:
either fold its logic into the canonical script or chain to it.

## 3. Turn it on for every future repo

Set a git template directory once; every `git init` and `git clone` afterward
copies its hooks into the new repo's `.git/hooks/`:

```bash
mkdir -p ~/.claude/git-template/hooks
cat > ~/.claude/git-template/hooks/commit-msg <<'EOF'
#!/usr/bin/env bash
# Delegates to the canonical hook so there is one source of truth.
exec "$HOME/.claude/git-hooks/commit-msg" "$@"
EOF
chmod +x ~/.claude/git-template/hooks/commit-msg
git config --global init.templateDir ~/.claude/git-template
```

The template shim delegates to the canonical script, so the rules stay in one
file. `init.templateDir` is additive and only affects newly created or cloned
repos; it never overrides an existing repo's hooks.

## 4. Verify

```bash
# In a throwaway repo, a non-conventional message is rejected:
git init -q /tmp/hooktest && cd /tmp/hooktest
git config user.email t@t && git config user.name t
echo x > f && git add f
git commit -m "just fix stuff"        # -> rejected
git commit -m "feat: add f"           # -> accepted
```

## Behavior summary

- Rejects any message whose header is not `type(scope): subject`.
- Subject case and trailing period are warnings, not failures (the linter only
  fails them under `--strict`).
- Strips `Co-Authored-By: ...Claude...` and `Generated with Claude Code` lines;
  preserves a human co-author trailer.
- Skips linting for merge, revert, reapply, fixup, squash, and amend messages.
- `git commit --no-verify` bypasses the hook for one commit.
