---
name: conventional-commits
description: >-
  Write and validate commit messages, squash messages, rebase edits, and PR
  titles against the Conventional Commits 1.0.0 specification. Use whenever
  committing (git commit), staging a change, squashing commits during rebase,
  amending a commit message, choosing a commit type, writing a PR title, or
  anytime the user asks for a conventional or spec-compliant commit message.
  Enforces type/scope/breaking-change/body/footer rules and maps them to
  semantic versioning.
---

# Conventional Commits

Every commit message produced under this skill follows Conventional Commits
1.0.0. Spec details: [reference/spec.md](reference/spec.md). Full validation:
[scripts/lint-commit.sh](scripts/lint-commit.sh).

## The Format

```
<type>[scope][!]: <description>

[body]

[footer(s)]
```

The header is mandatory: `type`, optional `scope` in parentheses, optional `!`,
then `: ` and the description. Body and footers are optional, each preceded by a
blank line.

## Choosing a Type

The spec defines semantics only for `feat` and `fix`. Other types are allowed
and have no SemVer effect unless they carry a breaking change. Default to the
Angular convention set:

| Type       | Use for                                                                  | SemVer   |
|------------|--------------------------------------------------------------------------|----------|
| `feat`     | A new feature visible to users/consumers of the code                     | MINOR    |
| `fix`      | A bug fix                                                                | PATCH    |
| `perf`     | A change that improves performance                                       | (none)   |
| `refactor` | Code restructuring with no behavior or API change                        | (none)   |
| `docs`     | Documentation only                                                       | (none)   |
| `style`    | Formatting, whitespace, semicolons: no logic change                      | (none)   |
| `test`     | Adding or correcting tests                                               | (none)   |
| `build`    | Build system or external dependencies (scopes: gulp, npm, cargo)         | (none)   |
| `ci`       | CI configuration files and scripts                                       | (none)   |
| `chore`    | Routine tasks that don't fit the above (avoid when a better type exists) | (none)   |
| `revert`   | Reverting a prior commit                                                 | (none)   |

Decision order: if it adds a capability, `feat`. If it fixes incorrect
behavior, `fix`. Otherwise pick the most specific type from the table. Reach
for `chore` only as a last resort. Types are case-insensitive, but use
lowercase for consistency.

## Scope

Optional. A noun naming the affected section of the codebase, in parentheses:
`fix(parser): handle empty input`. Lowercase, short, one word when possible.
Match scopes already used in the project history (`git log --oneline | grep
-oE '\([a-z-]+\)' | sort -u`) rather than inventing new ones. Omit it if the
change crosses several areas or no clear scope exists.

## Description (Subject)

- Imperative, present tense: "add", "fix", "drop", not "added" or "adds".
- Lowercase first word, no trailing period.
- Completes the sentence "If applied, this commit will ___".
- Target ~50 characters, hard cap 72 (includes the `type(scope): ` prefix).
- State what changed, not that something changed. "fix: parser crash on empty
  input" beats "fix: bug fix".

## Body

Optional. Include it when the why, motivation, or trade-offs are not obvious
from the subject. Skip it when the subject is self-evident.

- One blank line after the subject.
- Wrap at 72 characters.
- Explain why, not what (the diff already shows what). Per global artifact
  rules: declarative, no conversational voice ("we", "let's", "now").
- Reference prior behavior or constraints that motivated the change.

## Footers

Optional, after a blank line. Two purposes: issue/ticket references and
metadata tokens. Format `<token><separator><value>` where separator is `:` or
`#`. Token words are joined with `-` (e.g. `Reviewed-by`, `Co-authored-by`,
`Refs`, `Fixes #123`).

## Breaking Changes

A breaking change MUST be flagged exactly one of two ways:

1. `!` immediately before the colon: `feat(api)!: rename create to open`.
2. A `BREAKING CHANGE:` footer with a description of the break and a migration
   note.

The `!` and the footer may both be used for emphasis, but the footer is what
communicates impact. `BREAKING CHANGE` is the only all-uppercase token; it
spells the words with a space, not a hyphen. A breaking change of any type
triggers a MAJOR release, not just `feat`.

## SemVer Mapping

`fix:` -> PATCH. `feat:` -> MINOR. Any commit with `BREAKING CHANGE` (or `!`)
-> MAJOR. All other types bump nothing unless they carry a breaking change.

## Writing the Message

Apply the global artifact rules to commit text:

- Declarative, not conversational. No "we", "let's", "I", "now".
- Say why, not what. The subject states the change; the body explains the
  reason. Do not restate the diff.
- No em dashes. Use commas, colons, or parentheses.
- Self-contained. A cold reader of `git log` understands it without the PR or
  chat that produced it.

Constructing the commit programmatically:

```bash
git commit -F - <<'EOF'
feat(parser): reject unbalanced brackets early

The lexer previously emitted tokens for mismatched brackets and deferred the
error to the parser, which produced confusing messages pointing far from the
cause. Rejecting at lex time localizes the error to its source line.

Fixes #142
EOF
```

Multi-paragraph bodies, multiple footers, and a blank line before footers are
all valid.

## Validation

Check a message against the spec before committing or on demand:

```bash
./scripts/lint-commit.sh                 # validate HEAD
./scripts/lint-commit.sh <sha>           # validate a specific commit
./scripts/lint-commit.sh -f <file>       # validate a prepared message file
./scripts/lint-commit.sh -m "feat: ..."  # validate a literal message
```

The script exits non-zero on violations and prints each problem with the
offending line. Run it on the staged message file before `git commit` when the
user wants strict compliance.

## Enforcing on every commit (git hook)

To make validation automatic instead of on-demand, install a `commit-msg` hook
that runs this linter (and strips Claude attribution trailers) on every
`git commit`. Full setup, including a canonical script, per-repo install, and a
git template that covers future repos, is in
[reference/hook-setup.md](reference/hook-setup.md). Bypass a single commit with
`git commit --no-verify`.

## Examples

Good:

```
feat(auth): issue short-lived refresh tokens

Refresh tokens previously lived 90 days. Reducing to 7 days limits the window
of a stolen token, at the cost of more frequent re-auth on devices without
secure storage. Rotation is handled by the existing token endpoint.

Closes #482
```

```
fix!: guard against null user in session restore

Sessions saved before v2.3 lack the user object the restore path now reads.
A null check falls back to the login screen instead of throwing.

BREAKING CHANGE: session restore no longer resurrects pre-2.3 anonymous
sessions; affected users must sign in again.
```

```
docs: clarify retry semantics in README
```

Fixed (the originals violated the spec):

- `Updated the README` -> `docs: clarify retry semantics in README`
  (missing type prefix)
- `fix: Fixed the bug.` -> `fix: guard null user in session restore`
  (non-imperative, trailing period, vague)
- `feat(api):rename endpoint` -> `feat(api)!: rename endpoint`
  (no space after the colon)
- `feat: break the API` -> `feat!: ...` with a `BREAKING CHANGE:` footer
  (unflagged breaking change)
