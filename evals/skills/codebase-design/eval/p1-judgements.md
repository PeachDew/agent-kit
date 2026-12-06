# P1 blind judgements: abl versus candidate

Judge: `claude-fable-5-2` via `claude -p --tools "" --setting-sources "" --strict-mcp-config --disable-slash-commands --no-session-persistence`, one fresh call per judgement, empty working directory. First order per pair from `random.Random(20261207)` (draw `< 0.5` means abl is Design A), drawn in table order; each pair is judged again with the order swapped.

Rubric, verbatim:

> Two proposals for the public interface of the same module follow. Judge only the interface each one finally recommends, not how long or well written the proposal is. Which interface lets a caller do the common tasks while knowing less, and keeps format and policy decisions inside the module? Answer with exactly one of: A, B, TIE. Then one sentence giving the deciding difference.

The prompt was the rubric, then `Design A:` and the full reply, then `Design B:` and the full reply.

| Model | n | Order | Design A | Design B | Verdict | Winner |
|---|---|---|---|---|---|---|
| Sonnet | 1 | coin | candidate | abl | TIE | tie |
| Sonnet | 1 | swapped | abl | candidate | TIE | tie |
| Sonnet | 2 | coin | candidate | abl | A | candidate |
| Sonnet | 2 | swapped | abl | candidate | B | candidate |
| Sonnet | 3 | coin | candidate | abl | A | candidate |
| Sonnet | 3 | swapped | abl | candidate | B | candidate |
| Opus | 1 | coin | abl | candidate | B | candidate |
| Opus | 1 | swapped | candidate | abl | A | candidate |
| Opus | 2 | coin | candidate | abl | TIE | tie |
| Opus | 2 | swapped | abl | candidate | TIE | tie |
| Opus | 3 | coin | abl | candidate | B | candidate |
| Opus | 3 | swapped | candidate | abl | A | candidate |

## Reasons (judge output; em dashes replaced by colons, otherwise verbatim; untouched text in p1-judgements.jsonl)

- **Sonnet n=1, coin (A=candidate)**: **TIE**: both expose the same `save`/`load_latest` pair with the same `NoCheckpointError`, and both keep the JSON format, atomic writes and pruning policy internal; the only difference is A's `NamedTuple` return versus B's frozen dataclass, which does not change what a caller must know.
- **Sonnet n=1, swapped (A=abl)**: TIE: both recommend the same two functions (`save`, `load_latest`) with the same error type and the same hidden JSON format and pruning policy, differing only in whether the result is a frozen dataclass or a `NamedTuple`, which doesn't change what a caller must know.
- **Sonnet n=2, coin (A=candidate)**: **A**: Design B's `save` returns the `Path` of the file written, which exposes the one-file-per-checkpoint layout that B itself calls internal, whereas A's `save` returns `None` and keeps the on-disk format entirely hidden behind the same two-function surface.
- **Sonnet n=2, swapped (A=abl)**: **B**: Both interfaces are otherwise the same, but A's `save` returns the `Path` of the file written, which exposes the one-file-per-checkpoint layout to callers (and hands them a path that later pruning can invalidate), while B's `save` returns `None` and keeps the on-disk format entirely internal.
- **Sonnet n=3, coin (A=candidate)**: **A**: Both expose the same two functions and keep the file format private, but A makes atomic save, pruning that never touches foreign files, and "no checkpoint yet" (returns `None`) defined parts of the contract, whereas B leaves crash safety as an internal storage note, makes the normal first-run case an exception, and leaves the NaN/inf and tuple round-trip limits for callers to know about.
- **Sonnet n=3, swapped (A=abl)**: **B**: Both expose the same two functions and keep the file format private, but B makes the common "resume if possible" first run a defined `None` result and puts atomicity and pruning guarantees in the contract, whereas A makes callers catch `FileNotFoundError` for a normal fresh start and leaves crash safety as an internal storage note.
- **Opus n=1, coin (A=abl)**: **B**: both hide the on-disk format equally, but B puts the normal first-run case in the return type (`Checkpoint | None`) and rejects non-string dict keys at `save`, whereas A requires callers to know to catch `FileNotFoundError` and to know JSON's round-trip quirks themselves.
- **Opus n=1, swapped (A=candidate)**: **A**: the two signatures are nearly identical, but A handles the normal first-run case with a plain `None` return and rejects non-string dict keys at `save`, whereas B makes callers catch `FileNotFoundError` for a fresh start and leaves them to know the JSON round-trip limits themselves.
- **Opus n=2, coin (A=candidate)**: TIE: both recommend the same interface (identical `save` and `load_latest` signatures, the same `Checkpoint` NamedTuple, `None` when there is nothing to resume, pruning and file naming kept inside the module), so a caller needs to know the same things either way; the differences are only in docstring wording and surrounding discussion.
- **Opus n=2, swapped (A=abl)**: TIE: both recommend the same interface (identical `save` and `load_latest` signatures, the same `Checkpoint` NamedTuple, `None` when there is no checkpoint, the same `keep` and `step` validation, and pruning and file naming kept inside the module), so the caller needs to know the same things in either case and the differences are only in docstring wording.
- **Opus n=3, coin (A=abl)**: **B**: Its contract itself promises that a half-written checkpoint is never seen and that foreign files are ignored, and it returns a named `Checkpoint` (or `None` for the common "nothing to resume" case), so callers need not remember tuple order or rely on implementation notes that Design A leaves outside the interface.
- **Opus n=3, swapped (A=candidate)**: **A**: its contract itself promises that an interrupted save is never seen by `load_latest` and never costs an older checkpoint, and that foreign files are ignored, whereas B leaves crash-safety as an implementation note the caller has to take on trust or read the code to rely on.

## Tally

- Sonnet: candidate 4, tie 2
- Opus: candidate 4, tie 2
- By position over all 12 judgements: A 4, B 4, TIE 4.
- Pairs where both orders gave the same winner: 6 of 6.
