---
name: conventional-commits
description: >-
  Write commit messages, squash messages, amended messages, and pull request
  titles. Use whenever committing (git commit), squashing or rewording during
  a rebase, amending a message, choosing a commit type, or titling a pull
  request, including in a repository whose history uses another style.
---

# Commit messages

A commit message is read later by someone scanning the history, and by tools
that build changelogs and pick version numbers. It has to tell them four
things.

## What every message must say

1. **What kind of change it is.** A feature, a fix, and housekeeping are
   sorted apart by readers and by tools.
2. **What changed.** One specific line. "fix parser crash on empty input",
   not "bug fix".
3. **Why, when the diff cannot say.** The motivation, the earlier behaviour,
   or the trade-off. Leave it out when the subject already makes it obvious.
4. **Whether it breaks existing callers.** A breaking change is marked so
   that nobody can miss it, whatever kind of change it is.

## The format

The four points are written in the Conventional Commits format (version 1.0.0;
rules in [reference/spec.md](reference/spec.md)). Use it by default, including
in a repository whose earlier commits use another style.

```
<type>[(scope)][!]: <description>

[body]

[footers]
```

**Type** says the kind of change. Pick the first that fits:

| Type | Use for |
|---|---|
| `feat` | A new capability for users or callers |
| `fix` | A correction to wrong behaviour |
| `perf` | Faster or lighter, same behaviour |
| `refactor` | Restructured code, same behaviour and interface |
| `docs` | Documentation only |
| `test` | Tests only |
| `build` | Build system or dependencies |
| `ci` | CI configuration |
| `style` | Formatting only |
| `revert` | Undoing an earlier commit |
| `chore` | Routine work that fits none of the above |

**Scope** is optional: one lowercase noun for the part of the codebase, as in
`fix(parser): ...`. Reuse scopes already in the history. Leave it out when the
change spans several parts.

**Description** says what changed: imperative ("add", not "added"), lowercase
first word, no trailing period, at most 72 characters including the prefix.
It completes "If applied, this commit will ...".

**Body** says why. One blank line after the header, lines wrapped at 72.

**Breaking change**: put `!` before the colon, add a footer that starts
`BREAKING CHANGE: ` and says what breaks and how to migrate, or do both.

```
feat(api)!: rename create to open

BREAKING CHANGE: create() is removed. Call open() with the same arguments.
```

**Footers** follow a blank line, one per line, as `Token: value` or
`Token #123`, for example `Fixes #142` or `Reviewed-by: Name`.

Tools that read this format map `fix` to a patch release, `feat` to a minor
release, and any breaking change to a major release.

## Example

```
fix(auth): reject refresh tokens older than seven days

Tokens previously lived 90 days, which left a long window for a stolen
token. Devices without secure storage now re-authenticate more often.

Fixes #482
```

## Checking a message

`scripts/lint-commit.sh` (in this skill's directory) checks a message against
the format and exits non-zero on a violation:

```bash
scripts/lint-commit.sh -m "feat: add retry"   # a literal message
scripts/lint-commit.sh -f <file>              # a message in a file
scripts/lint-commit.sh <sha>                  # an existing commit
```

To run the check on every commit, install the hook described in
[reference/hook-setup.md](reference/hook-setup.md). When that hook rejects a
commit, the message is at fault: fix the message and commit again.
