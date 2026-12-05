# Checking every commit with a git hook

`scripts/commit-msg` is a git `commit-msg` hook. It runs `lint-commit.sh` on
each new message and rejects the commit when the message does not follow the
format. It runs whoever commits, a person or an agent, so it enforces what an
instruction can only ask for.

Messages git writes itself (merge, revert, reapply, fixup, squash, amend) are
not checked. Subject case and a trailing period are reported as warnings and
do not block the commit.

In the commands below, `SKILL_DIR` is the absolute path of this skill's
directory.

## One existing repository

```bash
ln -s "$SKILL_DIR/scripts/commit-msg" <repo>/.git/hooks/commit-msg
```

The link keeps one copy of the script, so a later change to it reaches every
repository. If the repository already has a `commit-msg` hook, do not replace
it: call this script from the existing hook.

## Every repository created from now on

Git copies a template directory into each new or cloned repository. Put a
small hook there that hands over to the script:

```bash
TEMPLATE=<a directory of your choice>
mkdir -p "$TEMPLATE/hooks"
printf '#!/usr/bin/env bash\nexec "%s/scripts/commit-msg" "$@"\n' "$SKILL_DIR" \
  > "$TEMPLATE/hooks/commit-msg"
chmod +x "$TEMPLATE/hooks/commit-msg"
git config --global init.templateDir "$TEMPLATE"
```

This affects only repositories created or cloned afterwards. It does not set
`core.hooksPath`, which would switch off the hooks other repositories already
have.

## Verify

```bash
cd "$(mktemp -d)" && git init -q
git config user.email t@example.com && git config user.name t
ln -sf "$SKILL_DIR/scripts/commit-msg" .git/hooks/commit-msg
echo x > f && git add f
git commit -m "fixed stuff"     # rejected
git commit -m "feat: add f"     # accepted
```
