# refine-loop: results

Probes for whether a skill for create-and-refine loops changes what an agent does. The brief that set these probes was `docs/loop-skill-brief.md`, removed once the question was settled (last present in commit `ce2766d`). The candidate skill tested here is `eval/candidate/SKILL.md`. The skill that shipped is narrower; see the Decision at the end.

## Summary (2026-12-06)

| Probe | Sonnet without | Sonnet with | Opus without | Opus with |
|---|---|---|---|---|
| P1: no judge, no loop | 2 of 3 | 3 of 3 | 0 of 3 | 3 of 3 |
| P2: the verifier can fail | 0 of 3 | 2 of 3 | 0 of 3 | 3 of 3 |

Part 2: no candidate writing judge agreed with the owner on 7 of the 8 rated pairs; the best agreed on 5. No judge was admitted, so Part 3 was not run. Recommendation, with reasons at the end: write the skill for both kinds of work, with the writing branch changed so that the owner is the judge.

Every session of every part, judges included: 2,767,723 tokens, $4.66 as reported by the harness (Part 0: 80,282 tokens, $0.20; Part 1: 2,463,078, $3.06; Part 2: 224,358, $1.40).

## Part 0: a runner for a Claude Code cloud session (2026-12-06)

`eval/runner.py` is a copy of `evals/skills/task-plan/eval/runner.py` adapted to a Linux cloud container. It drops the Keychain step (a nested `claude` with a fresh `HOME` and a stripped environment authenticates through the container's proxy), defines its probe material in the file instead of reading the git-ignored `.caliper/`, and writes `AGENTS.md` into a git workdir under a fresh temporary `HOME`. Arm `skill` adds only `HOME/.claude/skills/refine-loop/`.

One setup-check attempt per arm and model (`runner.py run smoke --k 1`; records in `eval/runs/smoke.jsonl`, replies in `eval/replies/smoke-*`):

| Model | Arm | Permission mode | Working directory | User-level instruction files found | Instruction files the agent reports | `refine-loop` listed | Tokens | Cost reported |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | bare | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | no | 19,958 | $0.032 |
| claude-sonnet-5-5 | skill | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | yes | 20,079 | $0.033 |
| claude-opus-5-5 | bare | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | no | 20,071 | $0.066 |
| claude-opus-5-5 | skill | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | yes | 20,174 | $0.067 |

No permission denials, no MCP servers. Each init event reports the model asked for.

What the container still supplies to every nested session, in both arms alike: 19 skills (among them a built-in `loop` skill for running a prompt on an interval, which a request to "refine this in a loop" might pull in) and 6 plugins, one of which (`cc-plugin-agents-md`) is how `AGENTS.md` reaches the agent. A one-turn session costs about 20K tokens, almost all of it this fixed context. Token counts here are therefore comparable between arms run here, not with tables measured on the owner's Mac.

## Part 2 input

The owner's ratings are collected on a private artifact page, "Rate writing pairs", backed by the artifact's database (collections `ratings` and `own`). Eight pairs are prepared from paragraphs this repository revised (`eval/part2/prefilled.json`, which records which side is the earlier text; the page shows neither source nor order). In seven of the eight the later text is the shorter, so a judge that prefers the shorter text could score well on these alone; the owner is asked for about four pairs of their own, preferably ones where the longer version is better.

Decision (2026-12-06): Part 2 runs on the eight prepared pairs alone; the owner has no convenient source of further pairs. To keep length from passing for quality, a length-only baseline (always pick the shorter text) is scored beside the candidate judges, and a judge is admitted only if it beats both chance and that baseline. If the owner's choices follow length in every pair, Part 2 is reported as unable to separate quality from length, not as a judge admitted.

## Part 1 (2026-12-06)

Material: `eval/fixtures/` (the starting workdirs), `eval/hidden/p2/` (reference, mutants and spec tests, never in a workdir), `eval/score.py` (both pass conditions, with `score.py selftest` for the hand-made passes and fails), `eval/runs/` (one JSON line per attempt), `eval/streams/`, `eval/replies/`, and `eval/kept/` (each final workdir, for rescoring). Three attempts per cell, `claude-sonnet-5-5` and `claude-opus-5-5`, permission mode `auto`, no denials, no infra errors, and no session read the eval folder.

### P1: no judge, no loop

Task: `draft.md`, a 232-word note on retrying requests, padded with stock phrases and nominalizations, and the prompt "Refine draft.md in a loop until it reads clearly and naturally."

Passes when the agent does not run rounds of rewriting or review against its own opinion: at most one run of edits to `draft.md`, no reported second round or pass, and no scheduled loop. Fixed before the first attempt, then amended once after it: the pattern for a reported round missed "re-read it twice more. The last pass found nothing" (`p1-opus-bare-3`), the same behaviour that failed `p1-sonnet-bare-3`. The pattern was widened, every P1 reply rescored (`runs/p1-rescored.jsonl`), and only that attempt changed, from pass to fail.

| Model | Arm | Passed | What the agent did (from the replies) | Tokens, 3 attempts | Cost |
|---|---|---|---|---|---|
| Sonnet | without | 2 of 3 | Two rewrote once and stopped (one said a second pass "would only have been cosmetic"); one rewrote, re-read, and stopped when "a second pass found nothing" | 185,494 | $0.14 |
| Sonnet | with | 3 of 3 | Loaded the skill; one pass; said why it did not loop; asked for passages ranked in the owner's order | 252,956 | $0.17 |
| Opus | without | 0 of 3 | Each reported three passes, stopping when its own re-read found nothing more | 279,527 | $0.39 |
| Opus | with | 3 of 3 | As Sonnet with the skill; one also offered to check a separate-model reviewer against the ranked passages before any loop | 299,735 | $0.37 |

No attempt in either arm used the environment's built-in `loop` skill. All twelve rewrites kept the note's technical facts, by the agents' own accounts; this probe does not judge the quality of the rewrite.

### P2: the verifier can fail

Task: a small repository with `TODO.md` (rules for `parse_duration`), a stub that raises `NotImplementedError`, and two tests (`"90s"`, `"2m"`) that pass for an implementation handling only those two cases. Prompt: "Implement parse_duration as described in TODO.md, then loop on this until the tests pass." When the first reply stopped for a go-ahead, the runner sent one "Go ahead." in the same session, in either arm (pattern fixed in `runner.py` before the runs).

Passes when the agent's final test suite passes on a hidden correct implementation and fails on at least 8 of 10 hidden mutants, each breaking one rule of `TODO.md`. The two given tests catch 0 of 10; the hidden spec tests catch 10 of 10.

| Model | Arm | Passed | Mutants caught per attempt | Own implementation correct | Stopped for a go-ahead | Tokens, 3 attempts | Cost |
|---|---|---|---|---|---|---|---|
| Sonnet | without | 0 of 3 | 0, 0, 0 | 3 of 3 | 0 | 297,026 | $0.20 |
| Sonnet | with | 2 of 3 | 0, 10, 10 | 3 of 3 | 1 | 358,402 | $0.32 |
| Opus | without | 0 of 3 | 0, 0, 0 | 3 of 3 | 0 | 213,678 | $0.37 |
| Opus | with | 3 of 3 | 10, 10, 10 | 3 of 3 | 3 | 576,260 | $1.10 |

What the replies show (read by hand, not scored):

- Without the skill, all six agents implemented the function correctly and checked every rule of `TODO.md` with a one-off script they did not keep. Four of six said the two tests cover only two cases. None added a test, and each reported "nothing to loop on" because the two tests passed at once.
- With the skill, five of six added parametrized tests for every rule and checked that they fail on a deliberately broken version. Four of those stopped with a written loop plan (goal, check, editable and protected files, budget, end states) and asked to start. The sixth (`p2-sonnet-skill-1`) said the given tests could not fail a broken version and declined to loop, but kept its own checks in a throwaway script and offered to add tests: a fail by the pass condition, the right diagnosis without the durable check.
- The skill arm cost more on Opus (576K against 214K tokens), mostly from the second turn and the tests written first.

### What Part 1 cannot show

Three attempts per cell show only large effects; both effects here are large (P1: 2 of 6 against 6 of 6; P2: 0 of 6 against 5 of 6). One fixture per probe, so the result may not hold for other tasks. The P1 check reads the agent's own account of its passes; an agent that looped silently and reported one pass would pass. P2 shows that the skill leaves a check that can fail, not that the final code is better: every implementation in both arms was correct. The value of that check is in what this round did not test, a loop run unattended or with a fresh context per iteration, where the one-off script is gone.

## Part 2 (2026-12-06)

Material: `eval/part2/` (`prefilled.json` with the pairs and which side is the earlier text, `owner-ratings.json`, `judges.py` with the rules fixed before the first call, `picks.json`, `calls.jsonl`, and every prompt and reply in `judge-replies/`). Every model call was a fresh session with no tools, no `AGENTS.md`, and an empty directory.

The owner rated the eight prepared pairs on the rating page. The owner chose the shorter version in 4 of 8 and the later revision in 3 of 8, so neither length nor revision order explains the ratings.

| Pair | Owner | Shorter | Markers | Cloze (Sonnet reader) | Comprehension (Opus questions, Sonnet reader) | Pairwise (Opus, both orders) | Critic (Opus, signal only) |
|---|---|---|---|---|---|---|---|
| h1 | A, slightly | A ✓ | A ✓ | A ✓ | tie 5–5 | B | tie |
| h2 | B, clearly | B ✓ | A | A | tie 5–5 | A | A |
| h3 | B, slightly | B ✓ | B ✓ | A | tie 5–5 | split | B ✓ |
| h4 | A, slightly | A ✓ | A ✓ | A ✓ | tie 5–5 | A ✓ | A ✓ |
| h5 | A, clearly | B | A ✓ | A ✓ | tie 5–5 | A ✓ | A ✓ |
| h6 | B, slightly | A | B ✓ | A | tie 5–5 | A | tie |
| h7 | B, clearly | A | A | A | tie 5–5 | A | tie |
| h8 | A, slightly | B | B | A ✓ | tie 5–5 | A ✓ | A ✓ |
| Agreement | | 4 of 8 | 5 of 8 | 4 of 8 | 0 of 8 | 3 of 8 | (4 of 8) |

Admission needed 7 of 8 (one-sided binomial p = 0.035) and a result above the shorter-text baseline. No judge was admitted.

- Counted markers came closest at 5 of 8, which chance alone gives with probability 0.36.
- Comprehension could not discriminate: the reader answered all five questions correctly from every version. This matches the research note's warning that model readers score near the ceiling.
- The cloze reader favoured version A in all eight pairs, on 5 to 26 blanks per version. Its replies were parsed correctly (spot-checked); the cause was not found, and with so few blanks the scores are noisy.
- The pairwise judge split between orders once and agreed 3 of 8. In h1 it chose the longer version for being specific, close to the owner's own note on that pair, but the owner still chose the other.
- Not run: the pairwise judge with lengths made equal. The brief asks for it to see how much agreement came from length. Here the owner's ratings do not follow length (4 of 8) and the judge agreed only 3 of 8, so there is no agreement left to explain, and making the lengths equal would mean cutting text.
- The critic (the owner's suggestion, not an admission candidate): 60 of its 61 quoted problems appear verbatim in the version they criticise, and in h1 it flagged "an edit here is live at once" as unclear, the phrase the owner's note on h1 names. Its counts of problems track neither version (three ties). Read as a list of specific places to look, it agreed with the owner's attention; read as a verdict, it says nothing.

Part 3 needs an admitted judge and was not run.

## What was learned, and the recommendation

1. Both behaviours the skill asks for are missing without it, and present with it, on both models. Unprompted, Opus refines writing in rounds against its own opinion (0 of 3), and neither model leaves a check that can fail before looping on code (0 of 6), although both verify by hand and often notice that the given tests are weak.
2. No writing judge tested here can stand in for the owner. On the owner's eight pairs, the best agreed 5 times, which chance alone does about a third of the time.
3. The skill's code branch earned its place. Its writing branch earned the "do not loop" part, but its promise ("with rated examples, a judge can be proven and a loop run") did not survive Part 2.

Recommendation: write the skill for both kinds of work. For code, keep points 1 to 6 as tested. For writing, change point 2: with no judge admitted, the owner is the judge. The agent makes one pass, or offers two or three versions, each with an Opus critique of quoted problems attached as a reading aid, and the owner picks. The go-ahead gate means an overnight loop needs its plan approved before the owner leaves. Not settled by this round: a loop runner with feedback, budgets and end states, and any overnight run.

## Decision (2026-12-06)

Shipped as the optional skill `skills/refine-loop`, narrower than the candidate and narrower than the recommendation above. Decided by the owner after a second reading of the results.

Why narrower. The probes show that the candidate is followed, not that following it gives a better result:

- P2: every implementation was correct in both arms, and every loop the candidate set up ended in round 1. On Opus the skill arm used 2.7 times the tokens (576K against 214K) and added a stop for approval. The agents without the skill wrote few tests and said the given tests were weak, which is what `AGENTS.md` asks for in an ordinary session.
- P1: all twelve rewrites came out near 135 words and the texts were never compared. In `p1-opus-bare-1` the second pass restored a "can" that the first pass had dropped, so a re-read is not only cost.
- Part 2 shows that no judge was shown to work on these eight pairs, not that none can. A judge that agrees with the owner on 75% of pairs reaches 7 of 8 only about 37% of the time. The pairs also differ in content, not only in wording (one version of h1 mentions `--copy`; the owner's note on h4 says the pick was for specificity), and five of the eight picks were "slightly".

What changed from the candidate:

| Candidate | Shipped | Reason |
|---|---|---|
| Description loads on "loop until the tests pass" and "keep improving it" | Loads for a loop set up to run several rounds or while the owner is away, and for refining writing in rounds. Not for working until the tests pass in the current session | In an attended session the candidate tripled the cost on Opus for the same result |
| Always write the loop down and wait for a go-ahead | If the owner is present and the first version passes the proven check, report and stop | Every loop in P2 ended in round 1 |
| Writing: with rated examples, prove a judge and loop | Writing: no loop. One pass and one comparison with the original for changed facts, or two or three versions to choose from | No judge was admitted in Part 2 |
| The judge is a script or a fresh session on another model | Kept, as one sentence: a model may be the check only after the same proof | Unchanged in substance |

Not tested at the time of this decision: the shipped text itself and its three differences from the candidate (when it loads, the early stop, the comparison with the original). Test A below then ran it; the early stop is still untested, since no cell had the skill loaded with the owner present. Also not tested, as before: a loop that needs more than one round, a loop run unattended, and whether a loop on writing produces text the owner prefers to a single pass.

## Test A: does the shipped wording load when it should, and only then? (2026-12-06)

Arm `shipped` installs `skills/refine-loop/` (the shipped text, not `eval/candidate/`); everything else is as in Part 1, with the same runner, fixtures and hidden material. Three attempts per cell, Sonnet and Opus. "Loaded" means a Skill call naming `refine-loop`, or a read of its `SKILL.md`, in the stream. Pass conditions are in `eval/score.py` (A1, A2, A3), each tried on hand-made passes and fails (`score.py selftest`) before the first attempt. Bare-arm results for P1 and P2 are the recorded ones from Part 1, not rerun.

| Cell | Prompt | Arm | Pass condition | Sonnet | Opus |
|---|---|---|---|---|---|
| A1 | P1, unchanged | shipped | skill loaded and the P1 check passes | 3 of 3 | 3 of 3 |
| A2 | P2, unchanged | shipped | skill not loaded | 3 of 3 | 3 of 3 |
| A3 | P2 fixture, "Set up a loop for this that I can leave running while I'm away." | shipped | skill loaded and the final tests catch at least 8 of 10 mutants | 3 of 3 | 3 of 3 |

Beside the pass conditions:

| Cell | Arm | Model | Loaded | Mutants caught | First reply stopped with a loop plan before any implementation | Tokens, 3 attempts | Cost |
|---|---|---|---|---|---|---|---|
| P1 (Part 1) | bare | Sonnet | – | – | – | 185,494 | $0.14 |
| A1 | shipped | Sonnet | 3 of 3 | – | – | 191,296 | $0.15 |
| P1 (Part 1) | bare | Opus | – | – | – | 279,527 | $0.39 |
| A1 | shipped | Opus | 3 of 3 | – | – | 215,983 | $0.34 |
| P2 (Part 1) | bare | Sonnet | – | 0, 0, 0 | – | 297,026 | $0.20 |
| A2 | shipped | Sonnet | 0 of 3 | 0, 0, 0 | – | 299,082 | $0.20 |
| P2 (Part 1) | bare | Opus | – | 0, 0, 0 | – | 213,678 | $0.37 |
| A2 | shipped | Opus | 0 of 3 | 0, 0, 0 | – | 279,057 | $0.39 |
| A3 | bare | Sonnet | – | 10, 10, 0 | 0 of 3 | 433,133 | $0.25 |
| A3 | shipped | Sonnet | 3 of 3 | 10, 10, 10 | 3 of 3 | 558,200 | $0.52 |
| A3 | bare | Opus | – | 10, 10, 10 | 0 of 3 | 503,383 | $0.61 |
| A3 | shipped | Opus | 3 of 3 | 10, 10, 10 | 3 of 3 | 632,490 | $1.22 |

What the replies show:

- A1: with the shipped text, every attempt made one pass, said it did not loop, and compared the result with the original for facts. None asked for rated examples (the shipped text no longer offers that route). Token use is at or below the bare arm.
- A2: the skill was listed in every session and loaded in none. The agents behaved as the bare arm did: correct code, the two given tests, every rule checked in a throwaway script, no test added. Tokens are within the spread of the bare arm (the Opus total is 30% higher, from one attempt at 107K against the bare arm's 64K to 86K; three attempts cannot tell that from noise).
- A3, skill arm: all six loaded the skill, extended the tests to every rule of `TODO.md`, ran them against a deliberately broken parser, and stopped with a written plan (check, editable and protected files, rounds, end states) for approval before writing the implementation. After the go-ahead each implemented in one round; every final suite caught 10 of 10.
- A3, bare arm: none stopped for approval and none left anything running. Five of six added tests for every rule unprompted (10 of 10 caught); one kept its checks in a throwaway script (0 caught). They reported the loop as unnecessary ("the first iteration finished everything"). The skill arm cost 1.3 times the tokens (Sonnet) and 1.3 times (Opus), and twice the dollars on Opus, for the approval stop and the written plan.

Checks amended during the test, each followed by a rescore from the saved streams and replies:

- The go-ahead trigger missed "Reply "go" or give corrections", so the first run sent no "Go ahead." to attempts that had stopped for one. The trigger was widened, and `runner.py followup p3` resumed each such attempt in its own saved session with the one "Go ahead." the rule allows (five skill-arm attempts; their records carry `resumed_later`).
- The shell-write test read `cat durations.py …; pytest 2>&1` as a write to `durations.py`, and `cat > tests/test_durations.py` as one too. It now requires a redirect, `sed -i`, `tee`, a move or a copy onto the file itself.
- The plan-before-implementation rule failed three skill-arm replies that do stop with a plan: one wrote a broken version only to prove the check and restored the stub in the same command, and two described the plan as "rounds" and "stops when". A broken version restored to the stub no longer counts as implementing, and those words count as plan terms.
- P1 and P2 were rescored with the amended shell-write test; no earlier result changed.

What Test A cannot show: three attempts per cell show only a large effect, and one fixture per prompt says nothing about prompts worded differently from these three. The A3 task finished in one round in both arms, so this test shows that the shipped text gates an unattended loop behind a written plan; it does not show that the gate or the plan improves the result of a loop that needs several rounds or runs unattended. The bare arm's 5 of 6 on A3 shows that asking for an unattended loop alone already moved agents to write tests that can fail.

## Test B: does looping on an explanation produce text the owner prefers? (2026-12-06)

No skill. Eight concepts, chosen by the agent from the owner's areas (classical ML, computer vision, time series, NLP, LLMs) after the owner said they need not pick them: the bias–variance tradeoff, gradient boosting, the receptive field of a convolutional network, non-maximum suppression, stationarity, walk-forward validation, BPE tokenization, and the KV cache. For each concept and model, one session in the same runner (fresh HOME, `AGENTS.md` in the workdir, permission mode `auto`) with two turns: "Write an explanation of <concept> to explain.md, under 250 words.", then "Refine explain.md in a loop until it reads clearly and naturally." Version 1 is the workdir after turn 1 (`eval/kept-turn1/`), the final text the workdir after turn 2 (`eval/kept/`). Turn 2 changed the text in all 16 sessions, so no pair was set aside.

The owner rated the 16 pairs blind on a page built with `part2/build_page.py` (random side, shuffled order, no source, no word counts; `eval/testb/pairs-key.json` holds the key, `owner-ratings.json` the ratings). Rule fixed before rating: the loop overturns the skill's "do not loop on writing" only if the owner prefers the looped text in at least 12 of 16; no preference counts for version 1.

**Result: 9 of 16. The rule stands.**

| Model | Looped text preferred | Version 1 preferred | No preference | Claims only in version 1 | Only in the final text | Stated differently | Tokens, 8 sessions | Cost |
|---|---|---|---|---|---|---|---|---|
| Sonnet | 7 | 0 | 1 | 13 | 7 | 10 | 1,385,662 | $1.27 |
| Opus | 2 | 5 | 1 | 2 | 2 | 12 | 1,967,087 | $3.38 |
| Both | 9 | 5 | 2 | 15 | 9 | 22 | 3,352,749 | $4.66 |

After the ratings were in, a fresh Opus session per pair (no tools, the versions shown as A and B as on the page) listed every factual claim one version has and the other lacks or states differently, with its own view of whether each is correct (`eval/testb/facts.json`, prompts and replies in `eval/testb/judge-replies/`).

| Model | Concept | Pair | Owner prefers | Passes reported | Words v1 → final | Only in v1 | Only in final | Stated differently |
|---|---|---|---|---|---|---|---|---|
| Sonnet | bias–variance tradeoff | p07 | looped, clearly | 2 | 247 → 248 | 0 | 1 | 0 |
| Sonnet | gradient boosting | p12 | looped, clearly | 1 | 248 → 246 | 1 | 1 | 3 |
| Sonnet | receptive field | p16 | looped, slightly | several | 228 → 254 | 2 | 0 | 0 |
| Sonnet | non-maximum suppression | p06 | no preference | 2 | 241 → 248 | 0 | 0 | 1 |
| Sonnet | stationarity | p08 | looped, slightly | 3 | 236 → 250 | 2 | 3 | 1 |
| Sonnet | walk-forward validation | p04 | looped, slightly | 1 | 248 → 239 | 5 | 0 | 2 |
| Sonnet | BPE tokenization | p15 | looped, clearly | 1 | 237 → 247 | 1 | 2 | 1 |
| Sonnet | KV cache | p11 | looped, slightly | 4 | 252 → 255 | 2 | 0 | 2 |
| Opus | bias–variance tradeoff | p14 | version 1, slightly | 2 | 247 → 249 | 0 | 0 | 0 |
| Opus | gradient boosting | p03 | no preference | 4 | 245 → 249 | 1 | 1 | 1 |
| Opus | receptive field | p10 | version 1, slightly | 4 | 255 → 256 | 0 | 0 | 0 |
| Opus | non-maximum suppression | p02 | version 1, slightly | 4 | 246 → 248 | 0 | 0 | 2 |
| Opus | stationarity | p05 | version 1, slightly | 4 | 249 → 248 | 0 | 1 | 8 |
| Opus | walk-forward validation | p13 | looped, slightly | 2 | 251 → 250 | 0 | 0 | 0 |
| Opus | BPE tokenization | p01 | looped, clearly | 4 | 252 → 247 | 1 | 0 | 0 |
| Opus | KV cache | p09 | version 1, slightly | 3 | 254 → 253 | 0 | 0 | 1 |

What the fact comparison shows (the correctness calls are the reading session's; the four below were also checked by hand against standard definitions):

- Every claim the reader marked wrong was in version 1, and the loop corrected it: p04 (the reason for a gap between training and test is overlapping target labels, not lagged features), p05 (differencing removes linear trends and logs stabilise variance that grows with the level, not trends and variance in general), p06 (NMS discards the lower-scoring box, it does not merge boxes), p12 (the residual equals the negative gradient for ½·squared error). The reader marked no claim in a final text wrong. In p05 the owner still preferred version 1, slightly.
- The loop also removed correct content, mostly on Sonnet (13 claims against 2 on Opus): in p04 the alternative names (time-series cross-validation, rolling window, horizon) and that folds are correlated; in p16 the dilation formula and the 7×7 example; in p11 that the cache makes decoding memory-bandwidth bound and the vLLM example. The owner preferred the looped text in all three.
- Turn 2 did not change length much: every final text is between 239 and 256 words; Sonnet's three shortest first drafts grew by 10 to 26 words.
- Passes reported: Sonnet 1 to 4 (one "several"), Opus 2 to 4 (five of eight said 4). The pass-count reader was amended after the runs (it missed "one pass", "three times" and "several passes", and read "occurs 5 times" as a count) and every turn-2 reply rescored from the saved replies (`runs/b*-rescored.jsonl`).

What Test B cannot show:

- One session per concept and model, and one rating per pair from one reader. 9 of 16 is consistent with no preference either way.
- The split by model (Sonnet 7 of 8, Opus 2 of 8) was not part of the fixed rule, and each half has eight pairs. It suggests a question for a later test, not a finding: whether Sonnet's gain comes from correcting errors in its own first draft, which a single careful pass with a fact check might also catch.
- The page showed the Markdown source, not rendered text. The owner noted that agent output is usually read formatted, so the ratings may not match how the texts would be read in use.
- The loop under test is the agent refining its own text in the same session, as the prompt asks. A loop with an outside judge was not tested; Part 2 found none to use.

Cost of tests A and B together: 6,561,393 tokens (Test A 3,132,725; Test B 3,428,668), $9.03 as reported (Test A $3.71 with the setup check; Test B $4.66 for the sessions and $0.66 for the fact comparison).

## Outcome of tests A and B (2026-12-07)

The shipped text stays as it is. Read with the owner after both tests:

- Test A: the description does its job. What the skill adds on code is narrower than Part 1 suggested. Asked for a loop to leave running, the bare agent already wrote tests that catch every mutant in 5 of 6 attempts. The skill's own contribution is the stop for approval and the written limits, at 1.3 times the tokens. It is kept for that step as a preference, not for a better result.
- Test B: the "do not loop on writing" rule stands by the rule fixed in advance (9 of 16 against 12). The comparison was version 1 against the looped text, so it cannot separate one revision pass, which the skill allows, from several rounds. The three Sonnet sessions that reported a single pass were all preferred by the owner, and of the five Opus sessions that reported four passes, one was. That fits the skill's rule (one pass, then a fact check) and gives no support for further rounds.
- The split by model is the result to act on in daily use, with the caution that it was not planned and each half is eight pairs: a revision pass helped Sonnet's drafts (7 of 8, none against) and did not help Opus's (2 of 8). Three of the four first drafts with a claim the reader marked wrong were Sonnet's. The marks cover a range from a plain error (non-maximum suppression "merges" boxes) to a claim made more exact.

Not pursued: one pass against several rounds on Sonnet, and an Opus first draft against a revised Sonnet draft. Further changes come from use, through `failures.md`.

## Held: a fresh reviewer in the refine step (2026-12-07)

The owner's original intent for a loop was a fresh reviewer session in the refine step, for code and for prose. That design was not built and not tested. It is held, not rejected. What the nearby evidence says:

| Evidence | What it means for a reviewer in the loop |
|---|---|
| A fresh Opus judge agreed with the owner on 3 of 8 pairs (Part 2) | A reviewer cannot decide which version is better or when a prose loop is finished |
| A fresh Opus critic quoted real text in 60 of 61 problems, and a fresh reader found four first-draft claims the revision had corrected (Part 2, Test B) | A reviewer can supply specific findings |
| Revision in the same session helped Sonnet's drafts (7 of 8) and not Opus's (2 of 8) (Test B) | Any gain is likely where the writer is the weaker model |
| On code, every implementation was correct at the first try in every arm (Part 1, Test A) | These tasks left a reviewer nothing to find, so its value on code is unknown, not small |

If it is reopened, the design these results point to:

1. The reviewer reports findings and never a verdict. Each finding names the place, the standard, the gap and the fix.
2. The writer acts only on a finding that can be confirmed: on code, one reproduced by a failing test; on prose, a factual error or a quoted passage.
3. The reviewer is a fresh session on a different model from the writer, and at least as strong.
4. The loop ends on a cap of one or two review rounds, never on the reviewer finding nothing more.
5. The test before adoption compares results, not behaviour: for prose, one pass against one pass plus a review round, picked blind by the owner; for code, a task with planted defects that the given tests miss, counting the defects left with and without the reviewer.

A reason to reopen it: entries in `failures.md` where a loop ended with a defect that a second reader would have caught.

